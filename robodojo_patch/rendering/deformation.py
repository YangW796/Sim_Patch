"""Transfer live PhysX surface geometry without loading Newton inside Kit."""
import numpy as np
from pxr import UsdGeom


def dynamic(path):
    return "/garment/" in path or path.endswith("/Isosurface")


def write_surfaces(root, stage, paths):
    arrays = {}
    for path in paths:
        if not dynamic(path) or path in arrays:
            continue
        mesh = UsdGeom.Mesh(stage.GetPrimAtPath(path))
        arrays[path] = np.asarray(mesh.GetPointsAttr().Get(), dtype=np.float32)
        if path.endswith("/Isosurface"):
            counts = np.asarray(mesh.GetFaceVertexCountsAttr().Get())
            if np.any(counts != 3):
                raise ValueError(f"Expected triangulated liquid surface at {path}")
            arrays[path + ".indices"] = np.asarray(mesh.GetFaceVertexIndicesAttr().Get(), dtype=np.int32)
    if arrays:
        np.savez(root / "surfaces.npz", **arrays)
