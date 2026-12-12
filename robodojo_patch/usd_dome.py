"""Sample an authored latitude-longitude environment for primary rays that miss."""

from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image
from pxr import UsdGeom, UsdLux


@lru_cache(maxsize=1)
def load_environment(path):
    if path.suffix.lower() == ".hdr":
        from imagecodecs import rgbe_decode

        return rgbe_decode(path.read_bytes())
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"))


def dome_rotation(stage, xf):
    """Return world-to-latlong axes for column vectors."""
    rotation = np.asarray(xf.RemoveScaleShear())[:3, :3]
    if UsdGeom.GetStageUpAxis(stage) == UsdGeom.Tokens.z and np.allclose(rotation, np.eye(3)):
        # Unoriented RoboDojo studio HDRs use +Y forward and -X towards increasing U.
        return np.array([[-1.0, 0, 0], [0, 0, 1], [0, -1, 0]])
    return rotation


def fill_environment(rgb, missed, slopes, camera_xf, stage, time):
    if not missed.any():
        return {"background_pixels": 0}
    for prim in stage.Traverse():
        if not prim.IsA(UsdLux.DomeLight) or UsdGeom.Imageable(prim).ComputeVisibility(time) == "invisible":
            continue
        light = UsdLux.DomeLight(prim)
        intensity = light.GetIntensityAttr().Get(time)
        if intensity is not None and intensity <= 0:
            continue
        asset = light.GetTextureFileAttr().Get(time)
        if not asset or not asset.resolvedPath:
            continue
        fmt = light.GetTextureFormatAttr().Get(time)
        if fmt not in ("latlong", "automatic"):
            continue
        path = Path(asset.resolvedPath)
        if path.suffix.lower() not in (".hdr", ".png", ".jpg", ".jpeg"):
            continue
        tex = load_environment(path)
        coords = slopes[missed]
        direction = np.column_stack((coords, -np.ones(len(coords))))
        dome = UsdGeom.XformCache(time).GetLocalToWorldTransform(prim).RemoveScaleShear()
        direction = direction @ np.asarray(camera_xf)[:3, :3] @ dome_rotation(stage, dome).T
        direction /= np.linalg.norm(direction, axis=1)[:, None]
        # The USD latlong texture uses +Y up in dome-local space.
        x, y, z = direction.T
        u = (0.5 + np.arctan2(x, -z) / (2 * np.pi)) % 1
        v = np.arccos(np.clip(y, -1, 1)) / np.pi
        pixels = tex[
            np.minimum((v * tex.shape[0]).astype(int), tex.shape[0] - 1), (u * tex.shape[1]).astype(int)
        ]
        if path.suffix.lower() == ".hdr":
            linear = np.maximum(0, pixels)
            pixels = (linear / (1 + linear)) ** (1 / 2.2)
        else:
            pixels = pixels.astype(np.float32) / 255
        rgb[missed] = pixels
        return {
            "background_source": str(prim.GetPath()),
            "background_texture": str(path),
            "background_pixels": int(missed.sum()),
        }
    return {"background_source": "no supported visible dome texture", "background_pixels": 0}
