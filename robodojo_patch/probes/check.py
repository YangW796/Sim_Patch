import json
import os
import sys
import time
import traceback
from pathlib import Path

import numpy as np
from PIL import Image

from patch import WarpCapture, install

from . import native as robodojo


def check(env, out, task):
    manager = env.task_env.capture_manager
    assert isinstance(manager, WarpCapture)
    from env.seed_manager.seed_manager import SeedManager

    from dojo_runtime.catalog import layout_identity, layouts

    from .particles import read_state

    initial = read_state(env)
    if not initial and any(name == task for name, _, _ in layouts(robodojo.ROOT, particles=True)):
        raise RuntimeError("No native particle objects")
    if initial:
        np.savez(out / "initial.npz", **initial)
    names = list(robodojo.CAMERAS)
    start = time.perf_counter()
    frames = manager.step(cam_ids=[env.camera_ids[n] for n in names])
    views_seconds = time.perf_counter() - start
    views = {}
    for name, data in zip(names, frames):
        rgb = data["rgb"][0]["data"]
        depth = data["distance_to_image_plane"][0]["data"].squeeze(-1)
        Image.fromarray(rgb).save(out / f"{name}.png")
        np.save(out / f"{name}.npy", depth)
        valid = np.isfinite(depth) & (depth > 0)
        if valid.mean() < 0.01 or rgb.std() < 1:
            raise RuntimeError(f"Invalid {name} RGB-D")
        views[name] = dict(data["rgb"][0]["info"], valid=float(valid.mean()))
    (out / "views.json").write_text(json.dumps(views, indent=2))
    delta = env.lift_right()
    start = time.perf_counter()
    if initial:
        np.savez(out / "moved.npz", **read_state(env))
    frame = env.capture("wrist_right")
    wrist_seconds = time.perf_counter() - start
    Image.fromarray(frame.rgb).save(out / "after.png")
    np.save(out / "after.npy", frame.depth)
    moved = np.linalg.norm(
        np.subtract(frame.world_from_camera[:3, 3], np.array(views["wrist_right"]["pose"])[:3, 3])
    )
    if abs(delta - moved) > 0.003:
        raise RuntimeError(f"Vertical IK motion and wrist disagree TCP={delta}, wrist={moved}")
    if min(delta, moved) < 0.01 or np.array_equal(frame.depth, np.load(out / "wrist_right.npy")):
        raise RuntimeError(f"Insufficient motion TCP={delta}, wrist={moved}")
    if initial:
        from .particles import experiment

        diagnostics = experiment(env, out)
    if os.environ.get("DOJO_VERIFY_OBJECTS") == "1":
        from .object_motion import probe
        probe(env, out)
    seeds = SeedManager(env.config.eval_cfg)
    seeds.init_eval()
    source = Path(seeds.seed_info[env.layout_id]["scene_layout"])
    (out / "report.json").write_text(
        json.dumps(
            dict(
                task=task,
                particles=diagnostics if initial else None,
                layout=int(env.layout_id),
                eval_seed=int(seeds.eval_seed),
                **layout_identity(source),
                tcp_delta=delta,
                wrist_delta=moved,
                views_seconds=views_seconds,
                wrist_seconds=wrist_seconds,
                renderer=os.getenv("DOJO_RENDERER", "custom_warp") + " cuda:0",
            ),
            indent=2,
        )
    )


def main():
    out = Path(sys.argv[1]).resolve()
    task = sys.argv[2] if len(sys.argv) > 2 else "stack_bowls"
    sys.argv = sys.argv[:1]
    install(robodojo)
    backend = None
    try:
        backend = robodojo.load(task, int(os.environ.get("DOJO_LAYOUT_INDEX", "0")))
        check(backend, out, task)
    except BaseException:
        (out / "error.log").write_text(traceback.format_exc())
        raise
    finally:
        if backend is not None:
            backend.close()


if __name__ == "__main__":
    main()
