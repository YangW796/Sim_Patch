"""Native PBD readback and validation-only perturbations. No policy changes."""

import json

import numpy as np
from PIL import Image


def world(prim, points):
    from pxr import Usd, UsdGeom

    xf = np.asarray(UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(Usd.TimeCode.Default()))
    return np.asarray(points) @ xf[:3, :3] + xf[3, :3]


def read_state(env):
    scene = env.task_env.scene_manager
    state = {}
    for name, obj in scene._garment_objects[0].items():
        state["cloth_" + name] = np.array(obj.sample_mesh_vertices()[0], copy=True).reshape(-1, 3)
    for name, obj in scene._fluid_objects[0].items():
        state["water_" + name] = world(obj.point_instancer.GetPrim(), obj.get_particle_positions()[0])
    for k, x in state.items():
        if len(x) < 3 or not np.isfinite(x).all():
            raise ValueError(f"Invalid native PBD data for {k}")
    return state


def experiment(env, out):
    from pxr import Usd, UsdGeom, Vt
    from scipy.spatial.transform import Rotation
    import torch

    scene = env.task_env.scene_manager
    initial = read_state(env)
    cloth = scene._garment_objects[0]
    history = []
    dt = env.dt
    source = next(iter(initial))
    reference_z = float(np.median(initial[source][:, 2]))
    if cloth:
        # Launch a small patch of sleeve. All subsequent steps are unforced.
        obj = next(iter(cloth.values()))
        prim = obj.stage.GetPrimAtPath(obj.mesh_prim_path) if hasattr(obj, "stage") else obj._prim
        xyz = next(iter(initial.values()))
        center = xyz[xyz[:, 0].argmin()]
        weights = np.exp(-np.sum((xyz - center) ** 2, axis=1) / 0.015)
        xf = np.array(UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(Usd.TimeCode.Default()))
        local = weights[:, None] * (np.array([0.5, 0, 2.4]) @ np.linalg.inv(xf[:3, :3]))
        UsdGeom.Mesh(prim).CreateVelocitiesAttr().Set(Vt.Vec3fArray.FromNumpy(local.astype(np.float32)))
        schedule = [0.07, 0.17, 0.36, 0.8]

        def drive(t):
            pass
    else:
        # Move the source bottle only. Neither water positions nor velocities are authored.
        fluid = next(iter(initial.values()))

        def pose(o):
            return [np.asarray(a.cpu() if hasattr(a, "cpu") else a) for a in o.get_world_pose()]

        bottle = min(
            scene._rigid_and_dynamic_objects[0].values(),
            key=lambda o: np.linalg.norm(pose(o)[0][:2] - np.median(fluid, 0)[:2]),
        )
        pos, q = [a.copy() for a in pose(bottle)]
        print("test source", bottle.usd_prim_path, pos, q, dt, flush=True)
        rotation = Rotation.from_quat(q[[1, 2, 3, 0]])
        sign = 1 if pos[0] < 0 else -1
        schedule = [0.65, 1.4, 1.8, 2.25]

        def drive(t):
            a = np.clip((t - 0.7) / 1.0, 0, 1)
            angle = sign * 2.55 * a * a * (3 - 2 * a)
            q1 = (Rotation.from_rotvec([0, angle, 0]) * rotation).as_quat()[[3, 0, 1, 2]]
            h = min(1, t / 0.65)
            p = pos + np.array([0, 0, 0.24 * h * h * (3 - 2 * h)])
            current, orientation = pose(bottle)
            spin = (
                Rotation.from_quat(q1[[1, 2, 3, 0]]) * Rotation.from_quat(orientation[[1, 2, 3, 0]]).inv()
            ).as_rotvec()
            bottle.set_linear_velocity(
                torch.tensor(np.clip((p - current) / dt, -0.7, 0.7), dtype=torch.float32)
            )
            bottle.set_angular_velocity(torch.tensor(np.clip(spin / dt, -5, 5), dtype=torch.float32))

    step = 0
    for stop in schedule:
        while step < round(stop / dt):
            step += 1
            drive(step * dt)
            env.task_env.sim_step(render=False)
        state = read_state(env)
        np.savez(out / f"state-{step}.npz", **state)
        record = dict(step=step, seconds=step * dt, objects={})
        if not cloth:
            center, orientation = pose(bottle)
            record["bottle_pose"] = [center.tolist(), orientation.tolist()]
            local = Rotation.from_quat(orientation[[1, 2, 3, 0]]).inv().apply(state[source] - center)
            record["inside_envelope"] = float(
                np.mean(
                    (np.linalg.norm(local[:, :2], axis=1) < 0.045)
                    & (local[:, 2] > -0.064)
                    & (local[:, 2] < 0.16)
                )
            )
        for k, x in state.items():
            start = initial[k]
            # Remove best rigid alignment, so a change in pose alone cannot pass.
            a = start - start.mean(0)
            b = x - x.mean(0)
            u, _, v = np.linalg.svd(a.T @ b)
            if np.linalg.det(u @ v) < 0:
                u[:, -1] *= -1
            err = np.linalg.norm(a @ u @ v - b, axis=1)
            record["objects"][k] = dict(
                n=len(x),
                p95_mm=float(np.percentile(err, 95) * 1000),
                max_mm=float(err.max() * 1000),
                min_z=float(x[:, 2].min()),
                max_z=float(x[:, 2].max()),
            )
        frame = env.capture("front")
        record["pixels"] = env.task_env.capture_manager.particle_pixels["cam_head"]
        Image.fromarray(frame.rgb).save(out / f"motion-{step}.png")
        np.save(out / f"motion-{step}.npy", frame.depth)
        record["lifted_fraction"] = float(np.mean(state[source][:, 2] > reference_z + 0.1))
        record["median_z"] = float(np.median(state[source][:, 2]))
        history.append(record)
        (out / "motion.json").write_text(json.dumps(history, indent=2))
    diagnostics = dict(
        source=source,
        count=len(initial[source]),
        kind="cloth" if cloth else "fluid",
        systems=len(initial),
        peak_p95_mm=max(r["objects"][source]["p95_mm"] for r in history),
        visible_pixels=max(sum(r["pixels"].values()) for r in history),
        lift_fraction=history[0]["lifted_fraction"] if not cloth else None,
        drop_mm=(history[0]["median_z"] - history[-1]["median_z"]) * 1000 if not cloth else None,
    )
    if not cloth:
        diagnostics["in_bottle_at_lift"] = history[0]["inside_envelope"]
        diagnostics["in_bottle_at_end"] = history[-1]["inside_envelope"]
    (out / "diagnostics.json").write_text(json.dumps(diagnostics, indent=2))
    if diagnostics["visible_pixels"] < 10 or diagnostics["peak_p95_mm"] < 2:
        raise RuntimeError(f"No visible nonrigid response: {diagnostics}")
    if not cloth and (
        diagnostics["in_bottle_at_lift"] < 0.8
        or diagnostics["in_bottle_at_end"] > 0.5
        or diagnostics["lift_fraction"] < 0.8
        or diagnostics["drop_mm"] < 50
    ):
        raise RuntimeError(f"Check bottle contact and outflow: {diagnostics}")
    return diagnostics


def physics_errors(log):
    """Kit may return zero even when a particle collider failed to cook."""
    with log.open(errors="replace") as lines:
        return sorted(
            {
                line.split("[Error]", 1)[-1].strip()[:380]
                for line in lines
                if "[Error]" in line
                and (
                    "PhysX error:" in line
                    or "missing xformstack reset" in line
                    or "particle system" in line.lower()
                )
            }
        )
