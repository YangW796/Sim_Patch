"""RoboDojo pinhole views on a single immutable native USD snapshot."""

import json
import time

import numpy as np
from pxr import Gf, Usd
import warp as wp

from camera_rays import pinhole
from .render_view import render_view
from .scene_mesh import Scene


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
    from itertools import groupby

    views = json.loads((root / "views.json").read_text())
    offset = 0
    for _, batch in groupby(views, key=lambda v: v.get("scene_id")):
        group = list(batch)
        render_environment(root, device, group, offset)
        offset += len(group)


def render_environment(root, device, views, offset):
    start = time.perf_counter()
    stage = Usd.Stage.Open(str(root / "scene.usdc"))
    stage.SetEditTarget(stage.GetSessionLayer())
    scene_id = views[0].get("scene_id")
    if scene_id is not None:
        # Only edit the disposable flattened snapshot, never the live physics stage.
        parent = stage.GetPrimAtPath("/World/envs")
        selected = f"env_{scene_id}"
        if not parent or not parent.GetChild(selected):
            raise ValueError(f"No USD environment {selected}")
        for sibling in list(parent.GetChildren()):
            if sibling.GetName().startswith("env_") and sibling.GetName() != selected:
                sibling.SetActive(False)
    scene = Scene(stage, Usd.TimeCode.Default(), device)
    if offset == 0:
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
    for i, spec in enumerate(views, offset):
        start = time.perf_counter()
        info = {}
        rgb, depth = capture(scene, spec, 3 if device != "cpu" else 1, info)
        (root / f"{i}.json").write_text(json.dumps(info["particle_pixels"]))
        np.savez(root / f"{i}.npz", rgb=rgb, depth=depth)
        print("view_seconds", spec["name"], time.perf_counter() - start, flush=True)
