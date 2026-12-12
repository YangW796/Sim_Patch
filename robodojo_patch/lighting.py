"""Scene-space emitters and low frequency environment for the Warp RGB path."""

from functools import lru_cache
import os
from pathlib import Path

from dome import load_environment
import numpy as np
from pxr import Gf, UsdGeom, UsdLux
import warp as wp


@lru_cache(maxsize=2)
def sky_map(path):
    tex = load_environment(path)[::16, ::16, :3].astype(np.float32)
    if path.suffix.lower() != ".hdr":
        tex = (tex / 255) ** 2.2
    weights = np.sin(np.pi * (np.arange(len(tex)) + 0.5) / len(tex))
    mean = np.average(np.clip(tex, 0, 8).mean(axis=1), axis=0, weights=weights)

    # Convolve the lat-long panorama on a sphere, including the wrap at the seam.
    def directions(h, w):
        phi, theta = np.meshgrid(
            ((np.arange(w) + 0.5) / w - 0.5) * 2 * np.pi, (np.arange(h) + 0.5) / h * np.pi
        )
        return (
            np.stack((np.sin(phi) * np.sin(theta), np.cos(theta), -np.cos(phi) * np.sin(theta)), axis=-1)
            .reshape(-1, 3)
            .astype(np.float32)
        )

    small = tex[::4, ::4]
    dirs = directions(*small.shape[:2])
    kernels = np.exp(16 * (directions(32, 64) @ dirs.T - 1))
    kernels *= np.sqrt(np.maximum(0, 1 - dirs[:, 1] ** 2))
    blurred = kernels @ np.clip(small.reshape(-1, 3), 0, 10) / kernels.sum(axis=1, keepdims=True)
    scale = max(mean.mean(), 0.001)
    return np.clip(mean / scale, 0.65, 1.35), np.clip(blurred.reshape(32, 64, 3) / scale, 0, 4)


class Lighting:
    def __init__(self, stage, time, device):
        cache = UsdGeom.XformCache(time)
        lights, records = [], []
        ambient = np.zeros(3)
        env = np.zeros((32, 64, 3), dtype=np.float32)
        rotation = np.eye(3)
        for p in stage.Traverse():
            kind = p.GetTypeName()
            if kind not in ("RectLight", "DomeLight", "SphereLight", "DiskLight", "CylinderLight"):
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
                        rotation = np.asarray(cache.GetLocalToWorldTransform(p).RemoveScaleShear())[:3, :3]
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
        ambient = exposure * (0.10 + 0.38 * ambient)
        self.ambient = wp.vec3(*ambient)
        self.count = len(lights)
        data = np.asarray(lights or [np.zeros((4, 3))], dtype=np.float32)
        data[:, 3] *= exposure
        self.emitters = wp.array(data, dtype=wp.vec3, device=device)
        self.rotation = wp.mat33(*rotation.flatten())
        self.radiance = wp.array(env * exposure, dtype=wp.vec3, device=device)
        self.report = dict(sources=records, ambient=ambient.tolist(), exposure=exposure)
