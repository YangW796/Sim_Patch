"""Fixed-camera validation of independent object motion after renderer warmup."""
import json

import numpy as np
from PIL import Image


def probe(env, output):
    import omni.usd
    from pxr import UsdGeom

    stage = omni.usd.get_context().get_stage()
    manager = env.task_env.scene_manager
    objects = manager._articulation_objects[0]
    paths = env.task_env.capture_manager.rigid_paths
    roots = [o.usd_prim_path + "/" for o in objects.values()] if objects else [
        o.usd_prim_path + "/" for o in manager._rigid_and_dynamic_objects[0].values()
        if o.category_name != 'conveyor']
    if not paths:
        raise ValueError("The object probe requires a warmed Newton capture")
    targets = sorted({p for p in paths if any(p.startswith(r) for r in roots)})
    if not targets:
        raise RuntimeError(f"No scene object meshes for {roots}")

    def transforms():
        cache = UsdGeom.XformCache()
        return np.stack([np.asarray(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(p))) for p in targets])

    def capture(name):
        frame = env.capture("front")
        Image.fromarray(frame.rgb).save(output/f'{name}.png')
        np.save(output/f'{name}.npy', frame.depth)
        return frame

    before = capture("object-before")
    initial = transforms()
    changes = {}
    if objects:
        for key, obj in objects.items():
            joints = obj.get_all_joints_info()
            current = obj.get_current_joint_positions().clone()
            for name, data in joints.items():
                lo, hi, x = (float(data[k]) for k in ("lower","upper","position"))
                if not (0 < hi - lo < 10):
                    continue
                current[data["index"]] = x + .55 * ((hi if x-lo < hi-x else lo) - x)
                changes[f'{key}/{name}'] = [x, float(current[data["index"]])]
            obj.set_current_joint_positions(current)
        env.task_env.sim_step(render=False)
    else:
        for _ in range(round(2.0/env.dt)):
            env.task_env.sim_step(render=False)
    after = capture("object-after")
    delta = transforms() - initial
    np.testing.assert_allclose(before.world_from_camera, after.world_from_camera, atol=1e-6)
    result = dict(kind="joint" if objects else "free_run", targets=changes,
                  moving_meshes=int(np.sum(np.abs(delta).max(axis=(1,2)) > 1e-4)),
                  max_translation_mm=float(np.linalg.norm(delta[:,3,:3],axis=1).max()*1000),
                  max_matrix_delta=float(np.abs(delta).max()),
                  depth_pixels=int((np.abs(after.depth-before.depth)>.001).sum()),
                  rgb_pixels=int((np.abs(after.rgb.astype(float)-before.rgb).mean(-1)>5).sum()))
    (output/'object-motion.json').write_text(json.dumps(result,indent=2))
