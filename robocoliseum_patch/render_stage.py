"""Render a composed USD stage from an authored pinhole camera using Warp."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from pxr import Usd, UsdGeom
from camera_rays import camera_rays
from scene_mesh import Scene
from render_view import render_view


def render(
    stage, camera_path, time, width, height, device, target=None, masks=None, supersample=1, metadata=None
):
    camera = UsdGeom.Camera(stage.GetPrimAtPath(camera_path))
    if not camera or camera.GetProjectionAttr().Get(time) != "perspective":
        raise ValueError(f"Expected an authored perspective camera at {camera_path}")
    frustum = camera.GetCamera(time).frustum
    width, height = width * supersample, height * supersample
    slopes = camera_rays(camera, time, width, height, metadata, supersample)
    clipping = frustum.GetNearFar()
    near, far = clipping.GetMin(), clipping.GetMax()
    xf = UsdGeom.XformCache(time).GetLocalToWorldTransform(camera.GetPrim()).RemoveScaleShear()
    return render_view(
        Scene(stage, time, device), xf, slopes, near, far, supersample, target, masks, metadata
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", type=Path)
    p.add_argument("camera")
    p.add_argument("output", type=Path)
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--size", nargs=2, type=int, default=(640, 480), metavar=("WIDTH", "HEIGHT"))
    p.add_argument("--time", type=float)
    p.add_argument("--target", help="Exact task prim for visible pixel audit")
    p.add_argument("--supersample", type=int, choices=(1, 3), default=3)
    args = p.parse_args()
    if min(args.size) < 1:
        p.error("image dimensions must be positive")
    stage = Usd.Stage.Open(str(args.stage.resolve()))
    time = Usd.TimeCode.Default() if args.time is None else Usd.TimeCode(args.time)
    masks = []
    lighting = {}
    rgb, depth, count = render(
        stage, args.camera, time, *args.size, args.device, args.target, masks, args.supersample, lighting
    )
    args.output.mkdir(exist_ok=True, parents=True)
    Image.fromarray(rgb).save(args.output / "rgb.png")
    np.save(args.output / "depth_m.npy", depth)
    metadata = dict(
        **lighting,
        stage=str(args.stage.resolve()),
        camera=args.camera,
        device=args.device,
        size=args.size,
        triangles=count,
        hit_pixels=int(np.count_nonzero(depth)),
        rgb_std=float(np.std(rgb.astype(np.float32), axis=(0, 1)).mean()),
        depth_finite=bool(np.isfinite(depth).all()),
    )
    if args.target:
        Image.fromarray(masks[0]).save(args.output / "target-mask.png")
        metadata.update(target=args.target, target_pixels=int(masks[0].sum()))
    mappings = Path("/proc/self/maps")
    if mappings.exists():
        metadata["graphics_libraries_loaded"] = sorted(
            {
                line.split()[-1]
                for line in mappings.read_text().splitlines()
                if any(
                    name in line.lower()
                    for name in ("libvulkan", "libnvidia-glcore", "libegl.so", "libglx.so")
                )
            }
        )
    (args.output / "frame.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(metadata)
