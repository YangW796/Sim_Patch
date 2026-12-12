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


class Surfaces:
    """Track per-material cloth corners and replace changing liquid topology."""
    def __init__(self):
        self.bindings = {}
        self.meshes = {}

    def bind(self, shape, path, corners):
        if path.endswith("/Isosurface"):
            if any(p == path for p, _ in self.bindings.values()):
                raise ValueError("Changing liquid topology requires one material per surface")
            corners = None
        self.bindings[shape] = path, corners

    def update(self, root, matrices, poses, model):
        import warp as wp
        from pxr import Gf

        pointers = model.shape_source_ptr.numpy().copy()
        updated = {}
        with np.load(root / "surfaces.npz") as data:
            for shape, (path, corners) in self.bindings.items():
                xyz = data[path]
                if xyz.ndim != 2 or xyz.shape[1] != 3 or not np.isfinite(xyz).all():
                    raise ValueError(f"Invalid surface points for {path}")
                ids = data[path + ".indices"] if corners is None else corners
                if not ids.size or ids.size % 3 or ids.min() < 0 or ids.max() >= len(xyz):
                    raise ValueError(f"Invalid surface triangles for {path}")
                xf = matrices[shape]
                inv = np.asarray(Gf.Matrix4d(xf.tolist()).RemoveScaleShear().GetInverse())
                local = xf @ inv
                points = xyz @ local[:3, :3] + local[3, :3]
                if corners is not None:
                    # Match the UV-seam-expanded mesh in SensorCamera's material buffers.
                    points = points[ids]
                    ids = np.arange(len(points), dtype=np.int32)
                mesh = wp.Mesh(wp.array(points, dtype=wp.vec3, device=model.device),
                               wp.array(ids, dtype=wp.int32, device=model.device))
                updated[shape] = mesh
                pointers[shape] = mesh.id
        model.shape_source_ptr.assign(pointers)
        self.meshes = updated
        model.bvh_build_shapes(poses)

    def visible(self, indices, valid):
        counts = {}
        for shape, (path, _) in self.bindings.items():
            n = int(np.count_nonzero((indices == shape) & valid))
            if n:
                counts[path] = counts.get(path, 0) + n
        return counts
