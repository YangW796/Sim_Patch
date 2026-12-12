"""Inspect material/UV coverage across selected evaluation layouts without Kit."""

import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from pxr import Usd, UsdGeom, UsdShade

from dojo_runtime.catalog import dojo_root
from rendering.surface import surface, uv_corners


def inspect(path):
    stage = Usd.Stage.Open(path)
    rows = []
    for p in Usd.PrimRange.Stage(stage, Usd.TraverseInstanceProxies()):
        if (
            not p.IsA(UsdGeom.Mesh)
            or UsdGeom.Mesh(p).ComputePurpose() not in ("render", "default")
            or UsdGeom.Mesh(p).ComputeVisibility() == "invisible"
        ):
            continue
        binding = UsdShade.MaterialBindingAPI(p)
        uvs = [str(a.GetPrimvarName()) for a in UsdGeom.PrimvarsAPI(p).GetPrimvars() if a.HasValue()]
        mesh = UsdGeom.Mesh(p)
        counts = np.asarray(mesh.GetFaceVertexCountsAttr().Get())
        indices = np.asarray(mesh.GetFaceVertexIndicesAttr().Get())
        parts = []
        assigned = np.zeros(len(counts), dtype=bool)
        for subset in binding.GetMaterialBindSubsets():
            if subset.GetElementTypeAttr().Get() == "face":
                assigned[list(subset.GetIndicesAttr().Get())] = True
                parts.append(subset.GetPrim())
        if (~assigned).any():
            parts.append(p)
        for part in parts:
            m = UsdShade.MaterialBindingAPI(part).ComputeBoundMaterial()[0]
            color, tex, alpha = surface(p, Usd.TimeCode.Default(), part)
            assets = []
            if m:
                for shader in Usd.PrimRange(m.GetPrim()):
                    for a in shader.GetAttributes():
                        if a.HasAuthoredValueOpinion() and str(a.GetTypeName()) == "asset":
                            assets.append([a.GetName(), str(a.Get().path)])
            rows.append(
                dict(
                    mesh=str(part.GetPath()),
                    uv=uvs,
                    projected=bool(tex and uv_corners(p, indices, counts, Usd.TimeCode.Default()) is None),
                    material=str(m.GetPath()) if m else None,
                    color=list(map(float, color)),
                    texture=tex,
                    assets=assets,
                )
            )
    return rows


if __name__ == "__main__":
    root = dojo_root()
    from dojo_runtime.catalog import assets, layouts

    files = {}
    for task, _, data in layouts(root):
        for path in assets(root, data):
            files.setdefault(str(path), set()).add(task)
    with ProcessPoolExecutor(5) as pool:
        rows = {
            path: dict(tasks=sorted(files[path]), materials=info)
            for path, info in zip(files, pool.map(inspect, files))
        }
    Path(sys.argv[1]).write_text(json.dumps(rows, indent=1))
    print(
        len(rows),
        Counter(
            ("texture" if r["texture"] else "color" if r["color"] != [0.55] * 3 else "default")
            for item in rows.values()
            for r in item["materials"]
        ),
    )
