"""Base-color inputs authored by the RoboDojo MDL materials, sampled at camera hits."""

from collections import OrderedDict
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image
from pxr import Ar, Usd, UsdGeom, UsdShade

from .albedo import mdl_albedo, srgb


def surface(prim, time, binding=None):
    mesh = UsdGeom.Mesh(prim)
    display = mesh.GetDisplayColorAttr().Get(time)
    color = srgb(display[0]) if display else (0.55, 0.55, 0.55)
    material = UsdShade.MaterialBindingAPI(binding if binding is not None else prim).ComputeBoundMaterial()[0]
    if not material:
        return color, None, 1.0
    for child in Usd.PrimRange(material.GetPrim()):
        shader = UsdShade.Shader(child)
        if not shader:
            continue
        mdl = shader.GetSourceAsset("mdl")
        if mdl and "OmniGlass" in mdl.path:
            tint = shader.GetInput("glass_color").Get()
            return tuple(tint) if tint is not None else (0.95, 0.98, 1.0), None, 0.12
        if mdl:
            tint, texture = mdl_albedo(shader)
            if tint is not None or texture:
                return tint if tint is not None else (1.0, 1.0, 1.0), texture, 1.0
        if shader.GetIdAttr().Get() == "UsdPreviewSurface":
            diffuse = shader.GetInput("diffuseColor")
            value = diffuse.Get() if diffuse else None
            if value is not None:
                color = srgb(value)
            connected = diffuse.GetConnectedSource() if diffuse else None
            opacity = shader.GetInput("opacity")
            if connected:
                tex = UsdShade.Shader(connected[0].GetPrim()).GetInput("file")
                if tex and tex.Get() and tex.Get().resolvedPath:
                    return (
                        (1.0, 1.0, 1.0),
                        tex.Get().resolvedPath,
                        -1.0 if opacity and opacity.HasConnectedSource() else 1.0,
                    )
            if value is not None:
                return color, None, float(opacity.Get()) if opacity and opacity.Get() is not None else 1.0
        # OmniPBR constants are linear colors; RGB output is display encoded.
        base = shader.GetInput("diffuse_color_constant")
        if base and base.Get() is not None:
            color = srgb(base.Get())
        tex = shader.GetInput("diffuse_texture")
        if tex and tex.Get() and tex.Get().resolvedPath:
            return (1.0, 1.0, 1.0), tex.Get().resolvedPath, 1.0
    return color, None, 1.0


def uv_corners(prim, indices, counts, time):
    uv = UsdGeom.PrimvarsAPI(prim).GetPrimvar("st")
    if not uv:
        uv = UsdGeom.PrimvarsAPI(prim).GetPrimvar("uv")
    if not uv:
        return None
    raw = uv.ComputeFlattened(time)
    if raw is None or not len(raw):
        return None
    v = np.asarray(raw, dtype=np.float32)
    mode = uv.GetInterpolation()
    if mode == "faceVarying" and len(v) == len(indices):
        return v
    if mode in ("vertex", "varying"):
        return v[indices]
    if mode == "uniform":
        return np.repeat(v, counts, axis=0)
    return None


class TextureCache:
    """Bound decoded pixels by bytes. Package members share the archive stamp."""

    def __init__(self, limit=768 * 1024**2):
        self.limit = limit
        self.used = 0
        self.entries = OrderedDict()

    def read(self, path, alpha, support=False):
        package = Ar.IsPackageRelativePath(path)
        outer = Ar.SplitPackageRelativePathOuter(path)[0] if package else path
        stat = Path(outer).stat()
        key = (path, stat.st_ino, stat.st_size, stat.st_mtime_ns, alpha, support)
        hdr = path.rstrip("]").lower().endswith(".hdr")
        if key in self.entries:
            self.entries.move_to_end(key)
            return self.entries[key], hdr
        if package:
            asset = Ar.GetResolver().OpenAsset(Ar.ResolvedPath(path))
            if not asset:
                raise FileNotFoundError(path)
            data = asset.GetBuffer()
        if hdr:
            from imagecodecs import rgbe_decode

            pixels = rgbe_decode(data if package else Path(path).read_bytes())
        else:
            with Image.open(BytesIO(data) if package else path) as source:
                image = source.convert("RGBA" if alpha else "RGB")
                if support:
                    image.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
                    # Shared studio calibration for the mahogany MDL only.
                    # Do not white-balance the entire camera or recolor props.
                    if Path(path).name.lower() == "mahogany_planks_basecolor.png" and not alpha:
                        gains = (1.14, 0.87, 0.73)
                        image = image.point([min(255, round(i * g)) for g in gains for i in range(256)])
                pixels = np.asarray(image)
        if pixels.nbytes <= self.limit:
            while self.used + pixels.nbytes > self.limit:
                self.used -= self.entries.popitem(last=False)[1].nbytes
            self.entries[key] = pixels
            self.used += pixels.nbytes
        return pixels, hdr


_textures = TextureCache()


LINEAR = (np.arange(256, dtype=np.float32) / 255) ** 2.2


def shade_hits(rgb, hit, bary, faces, texcoords, surfaces, target, alpha=None):
    yy, xx = np.nonzero(hit)
    tri = hit[yy, xx] - 1
    owners = faces[tri]
    mask = np.zeros(hit.shape, dtype=bool)
    for idx in np.flatnonzero(np.bincount(owners)):
        path, texture, *opacity = surfaces[idx]
        coverage = opacity[0] if opacity else 1.0
        marked = target and (path == target or path.startswith(target.rstrip("/") + "/"))
        if not marked and not texture and coverage == 1:
            continue  # Opaque untextured faces are already shaded on the device.
        selected = owners == idx
        y, x = yy[selected], xx[selected]
        if marked:
            mask[y, x] = True
        if alpha is not None and coverage >= 0:
            alpha[y, x] = coverage
        if not texture:
            continue
        im, is_hdr = _textures.read(texture, coverage < 0, "/Table/" in path or "/Ground/" in path)
        w = bary[y, x]
        corners = texcoords[tri[selected]]
        st = (
            corners[:, 0] * w[:, :1]
            + corners[:, 1] * w[:, 1:]
            + corners[:, 2] * (1 - w.sum(axis=1, keepdims=True))
        )
        u, v = (st % 1).T
        height, width = im.shape[:2]
        rows = np.clip(((1 - v) * height).astype(int), 0, height - 1)
        cols = np.clip((u * width).astype(int), 0, width - 1)
        pixels = im[rows, cols]
        if coverage < 0 and alpha is not None:
            alpha[y, x] = pixels[:, 3].astype(np.float32) / 255
        pixels = pixels[:, :3]
        # Textured hits carry just the ray kernel's geometric shading factor.
        if is_hdr:
            rgb[y, x] *= np.maximum(0, pixels)
        else:
            rgb[y, x] *= LINEAR[pixels]
    return mask
