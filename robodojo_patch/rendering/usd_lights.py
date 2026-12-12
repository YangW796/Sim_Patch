"""Scene-space emitters and low frequency environment for the Warp RGB path."""

import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from pxr import Gf, Usd, UsdGeom, UsdLux

from .usd_dome import dome_rotation, load_environment


@lru_cache(maxsize=2)
def sky_map(path):
    tex = load_environment(path)[::16, ::16, :3].astype(np.float32)
    if path.suffix.lower() != ".hdr":
        tex = (tex / 255) ** 2.2
    weights = np.sin(np.pi * (np.arange(len(tex)) + 0.5) / len(tex))
    mean = np.average(np.clip(tex, 0, 8).mean(axis=1), axis=0, weights=weights)

    # Preserve HDR emitters. Angular spread is sampled by the shader.
    scale = max(mean.mean(), 0.001)
    from PIL import Image

    probe = np.stack(
        [
            np.asarray(Image.fromarray(c).resize((256, 128), Image.Resampling.BOX))
            for c in np.moveaxis(tex, 2, 0)
        ],
        axis=2,
    )
    probe = np.clip(probe / scale, 0, 36)

    # Separable angular filtering keeps high-intensity studio windows stable
    # when a single ray per pixel would otherwise flicker under wrist motion.
    def blur(image, sigma):
        r = int(3 * sigma)
        k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2).astype(np.float32)
        k /= k.sum()
        for axis, mode in ((1, "wrap"), (0, "edge")):
            pads = [(0, 0)] * 3
            pads[axis] = (r, r)
            buf = np.pad(image, pads, mode=mode)
            views = np.lib.stride_tricks.sliding_window_view(buf, len(k), axis=axis)
            image = np.einsum("ijkn,n->ijk", views, k)
        return image

    levels = np.concatenate((blur(probe, 2.2), blur(probe, 14.0)))
    return np.clip(mean / scale, 0.65, 1.35), levels


def read_lights(stage, time, env_id=None):
    cache = UsdGeom.XformCache(time)
    lights, records = [], []
    windows = []
    ambient = np.zeros(3)
    env = np.zeros((256, 256, 3), dtype=np.float32)
    rotation = np.eye(3)
    for p in Usd.PrimRange.Stage(stage, Usd.TraverseInstanceProxies()):
        kind = p.GetTypeName()
        if kind == "Mesh" and p.GetName().lower().endswith("_window"):
            path = str(p.GetPath())
            if env_id is None or f"/env_{env_id}/" in path:
                mesh = UsdGeom.Mesh(p)
                if mesh.ComputeVisibility(time) != "invisible":
                    bounds = mesh.ComputeWorldBound(time, "default", "render").ComputeAlignedRange()
                    if not bounds.IsEmpty():
                        windows.append(
                            (bounds.GetSize().GetLength(), list(bounds.GetMidpoint()), list(bounds.GetSize()))
                        )
        if kind not in ("RectLight", "DomeLight", "SphereLight", "DiskLight", "CylinderLight"):
            continue
        if env_id is not None and str(p.GetPath()).startswith("/World/envs/env_"):
            if str(p.GetPath()).split("/")[3] != f"env_{env_id}":
                continue
        if UsdGeom.Imageable(p).ComputeVisibility(time) == "invisible":
            continue
        api = UsdLux.LightAPI(p)
        power = api.GetIntensityAttr().Get(time) * 2 ** api.GetExposureAttr().Get(time)
        if power <= 0:
            continue
        tint = np.array(api.GetColorAttr().Get(time), dtype=float)
        record = dict(path=str(p.GetPath()), power=power)
        records.append(record)
        if kind == "DomeLight":
            asset = UsdLux.DomeLight(p).GetTextureFileAttr().Get(time)
            if asset and asset.resolvedPath:
                path = Path(asset.resolvedPath)
                if path.suffix.lower() in (".hdr", ".png", ".jpg", ".jpeg"):
                    color, radiance = sky_map(path)
                    rotation = dome_rotation(stage, cache.GetLocalToWorldTransform(p))
                    env += radiance * tint * power / 1000
                    tint *= color
            ambient += tint * power / 1000
            continue
        xf = cache.GetLocalToWorldTransform(p)
        u = v = Gf.Vec3d(0)
        if kind == "RectLight":
            rect = UsdLux.RectLight(p)
            u = xf.TransformDir(Gf.Vec3d(rect.GetWidthAttr().Get(time), 0, 0))
            v = xf.TransformDir(Gf.Vec3d(0, rect.GetHeightAttr().Get(time), 0))
        center = xf.ExtractTranslation()
        record.update(center=list(center), width=u.GetLength(), height=v.GetLength())
        lights.append([list(center), list(u), list(v), tint * power / 30000])
    # Keep an unlit layout visible without attaching a moving light to a camera.
    exposure = 2 ** float(os.environ.get("DOJO_WARP_EV", "0"))
    ambient = exposure * ((0.20 if not records else 0.10) + 0.38 * ambient)
    report = dict(sources=records, ambient=ambient.tolist(), exposure=exposure)
    if windows:
        _, center, extent = max(windows)
        report["window"] = dict(center=center, extent=extent)
    return lights, ambient, env, rotation, report
