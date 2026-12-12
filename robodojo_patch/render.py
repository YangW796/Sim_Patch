"""RoboDojo pinhole views on a single immutable native USD snapshot."""

import argparse
from functools import lru_cache
import json
import os
from pathlib import Path
import sys
import time

import numpy as np
from pxr import Gf, Usd
import warp as wp

# The external interpreter runs with -I. Only import from this patch directory.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_view import render_view
from scene_mesh import Scene


@lru_cache(maxsize=4)
def pinhole(width, height, fx, fy, cx, cy, samples):
    """Native integer pixel centers, including the center ray at odd sample counts."""
    x = (np.arange(width * samples) - ((cx + 0.5) * samples - 0.5)) / (fx * samples)
    y = (np.arange(height * samples) - ((cy + 0.5) * samples - 0.5)) / (fy * samples)
    slopes = np.empty((len(y), len(x), 2), dtype=np.float32)
    slopes[..., 0], slopes[..., 1] = x[None, :], -y[:, None]
    return slopes


def capture(scene, spec, samples, metadata=None):
    width, height = spec["size"]
    k = np.asarray(spec["K"])
    pose = np.asarray(spec["pose"])
    if not (np.isfinite(pose).all() and np.isfinite(k).all() and min(k[0, 0], k[1, 1]) > 1):
        raise ValueError("Invalid camera calibration")
    xf = Gf.Matrix4d(pose.T.tolist()).RemoveScaleShear()
    slopes = pinhole(width, height, k[0, 0], k[1, 1], k[0, 2], k[1, 2], samples)
    rgb, depth, count = render_view(scene, xf, slopes, *spec["clip"], samples, metadata=metadata)
    if depth.shape != (height, width) or rgb.shape != (height, width, 3):
        raise ValueError("Unexpected RGB-D dimensions")
    print(spec["name"], scene.device, count, "triangles", flush=True)
    return rgb, depth


def render_snapshot(root, device):
    start = time.perf_counter()
    stage = Usd.Stage.Open(str(root / "scene.usdc"))
    scene = Scene(stage, Usd.TimeCode.Default(), device)
    (root / "materials.json").write_text(
        json.dumps(
            dict(
                lighting=scene.lighting.report,
                display="luma-v1",
                projected_uv=scene.projected,
                bindings=[
                    dict(mesh=path, texture=tex, opacity=float(alpha)) for path, tex, alpha in scene.materials
                ],
            ),
            indent=2,
        )
    )
    print("scene_seconds", time.perf_counter() - start, flush=True)
    for i, spec in enumerate(json.loads((root / "views.json").read_text())):
        start = time.perf_counter()
        info = {}
        rgb, depth = capture(scene, spec, 3 if device != "cpu" else 1, info)
        (root / f"{i}.json").write_text(json.dumps(info["particle_pixels"]))
        np.savez(root / f"{i}.npz", rgb=rgb, depth=depth)
        print("view_seconds", spec["name"], time.perf_counter() - start, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--directory", type=Path)
    source.add_argument("--ack", type=int)
    p.add_argument("--device", choices=["cuda:0", "cpu"], default="cuda:0")
    args = p.parse_args()
    wp.init()
    if args.device != "cpu" and not wp.get_device(args.device).is_cuda:
        raise RuntimeError("No CUDA renderer")
    if args.directory:
        render_snapshot(args.directory, args.device)
    else:
        for line in sys.stdin:
            render_snapshot(Path(json.loads(line)), args.device)
            os.write(args.ack, b"1")
