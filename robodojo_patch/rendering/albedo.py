"""Read base-color inputs only. No network, material execution or filename-based task overrides."""

import posixpath
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
from pxr import Ar, UsdShade


def srgb(value):
    linear = np.clip(np.asarray(value, dtype=float)[:3], 0, 1)
    return tuple(np.where(linear <= 0.0031308, 12.92 * linear, 1.055 * linear ** (1 / 2.4) - 0.055))


def read_input(shader, name):
    port = shader.GetInput(name)
    return port.Get() if port else None


def image_path(value):
    return value.resolvedPath if value and getattr(value, "resolvedPath", None) else None


def related_asset(path, relative):
    if "://" in relative or relative.startswith("/"):
        return None
    if Ar.IsPackageRelativePath(path):
        archive, member = Ar.SplitPackageRelativePathInner(path)
        sibling = posixpath.normpath(posixpath.join(posixpath.dirname(member), relative))
        if sibling.startswith("../"):
            return None
        path = Ar.JoinPackageRelativePath(archive, sibling)
    else:
        path = str((Path(path).parent / relative).resolve())
    return str(Ar.GetResolver().Resolve(path)) or None


@lru_cache(maxsize=128)
def mdl_defaults(path, variant):
    asset = Ar.GetResolver().OpenAsset(Ar.ResolvedPath(path))
    if not asset:
        return None, None
    text = bytes(asset.GetBuffer()).decode(errors="replace")
    blocks = re.split(r"\bexport\s+material\s+(\w+)\s*\(", text)
    block = dict(zip(blocks[1::2], blocks[2::2])).get(variant, text if len(blocks) <= 3 else "")
    match = re.search(r"\b(?:color_diffuse|diffuse_tint|color_2|color_front)\s*:\s*color\(([^)]+)\)", block)
    tint = None
    if match:
        values = match[1].split(",")
        if len(values) == 3 and all(re.fullmatch(r"\s*[.0-9eE+-]+[fF]?\s*", v) for v in values):
            tint = srgb([float(v.strip().rstrip("fF")) for v in values])
    # Explicit base color wins. An ambiguous list of sRGB maps is not a reliable binding.
    pattern = r'texture_2d\(\s*"([^"]+)"\s*(?:/\*.*?\*/\s*)?,\s*::tex::gamma_(?:srgb|default)'
    maps = set(re.findall(pattern, block, re.S | re.I) or re.findall(pattern, text, re.S | re.I))
    maps = {
        name
        for name in maps
        if re.search(r"diffuse|albedo|base.?colou?r|[_-]diff[_.-]", Path(name).name, re.I)
    }
    return tint, related_asset(path, maps.pop()) if len(maps) == 1 else None


def library_albedo(shader):
    path = image_path(shader.GetSourceAsset("mdl"))
    if path and path.rstrip("]").lower().endswith(".mdl") and "://" not in path:
        return mdl_defaults(path, shader.GetSourceAssetSubIdentifier("mdl"))
    return None, None


def mdl_albedo(shader):
    # Authored MDL inputs override the defaults in the material library.
    # Multiple finishes can share a neutral albedo map with distinct linear tints.
    tint = read_input(shader, "diffuse_tint")
    if tint is not None:
        texture = image_path(read_input(shader, "diffuse_texture"))
        if not texture:
            _, texture = library_albedo(shader)
        return srgb(tint), texture
    factor = read_input(shader, "base_color_factor")
    port = shader.GetInput("base_color_texture")
    source = port.GetConnectedSource() if port else None
    if source:
        lookup = UsdShade.Shader(source[0].GetPrim())
        texture = image_path(read_input(lookup, "texture"))
        if texture:
            return srgb(factor) if factor is not None else (1.0, 1.0, 1.0), texture
    if factor is not None:
        return srgb(factor), None
    return library_albedo(shader)
