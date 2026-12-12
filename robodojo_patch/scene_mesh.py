"""Flatten visible USD geometry and its face-material bindings once per snapshot."""

from lighting import Lighting
import numpy as np
from pxr import Usd, UsdGeom, UsdShade
from surface import surface, uv_corners
import warp as wp


def projected_uv(points, indices, counts):
    """Approximate UV-less textured meshes with a local, per-face box projection."""
    starts = np.cumsum(counts) - counts
    if np.any(counts < 3):
        raise ValueError("Invalid polygon in projected mesh")
    vertices = points[indices]
    normal = np.cross(vertices[starts + 1] - vertices[starts], vertices[starts + 2] - vertices[starts])
    axis = np.repeat(np.argmax(np.abs(normal), axis=1), counts)
    local = (vertices - points.min(axis=0)) / np.maximum(np.ptp(points, axis=0), 1e-9)
    return np.take_along_axis(local, np.array([[1, 2], [0, 2], [0, 1]])[axis], axis=1).astype(np.float32)


def geometry(stage, time, projected):
    points, triangles, colors = [], [], []
    owners, uv_tris, materials = [], [], []
    gloss = []
    offset = 0
    cache = UsdGeom.XformCache(time)
    for prim in Usd.PrimRange.Stage(stage, Usd.TraverseInstanceProxies()):
        if not prim.IsA(UsdGeom.Mesh):
            continue
        mesh = UsdGeom.Mesh(prim)
        if mesh.ComputeVisibility(time) == "invisible" or mesh.ComputePurpose() not in ("default", "render"):
            continue
        xyz = np.asarray(mesh.GetPointsAttr().Get(time), dtype=np.float64)
        if not xyz.size or xyz.ndim != 2:
            continue
        xf = np.asarray(cache.GetLocalToWorldTransform(prim))
        counts = np.asarray(mesh.GetFaceVertexCountsAttr().Get(time))
        indices = np.asarray(mesh.GetFaceVertexIndicesAttr().Get(time), dtype=np.int32)
        starts = np.cumsum(counts) - counts
        keep = np.flatnonzero(counts >= 3)
        holes = mesh.GetHoleIndicesAttr().Get(time)
        if holes:
            keep = np.setdiff1d(keep, holes)
        if not len(keep):
            continue
        binding = UsdShade.MaterialBindingAPI(prim)
        groups = []
        assigned = np.zeros(len(counts), dtype=bool)
        for subset in binding.GetMaterialBindSubsets():
            if subset.GetElementTypeAttr().Get() != "face":
                continue
            faces = np.asarray(subset.GetIndicesAttr().Get(time), dtype=int)
            assigned[faces] = True
            groups.append((subset.GetPrim(), np.intersect1d(keep, faces)))
        groups.append((prim, keep[~assigned[keep]]))
        for section, faces in groups:
            if not len(faces):
                continue
            color, texture, opacity = surface(prim, time, section)
            uv = uv_corners(prim, indices, counts, time) if texture else None
            if texture and uv is None:
                uv = projected_uv(xyz, indices, counts)
                projected.append(str(section.GetPath()))
            mesh_id = len(materials)
            materials.append((str(prim.GetPath()), texture, opacity))
            roughness = 0.52
            material = UsdShade.MaterialBindingAPI(section).ComputeBoundMaterial()[0]
            if material:
                for shader in material.GetPrim().GetChildren():
                    for key in ("reflection_roughness_constant", "roughness", "roughness_factor"):
                        attr = shader.GetAttribute("inputs:" + key)
                        if attr and attr.Get(time) is not None:
                            roughness = float(np.clip(attr.Get(time), 0.12, 1.0))
                            break
            for k in range(1, int(counts[faces].max()) - 1):
                start = starts[faces[counts[faces] > k + 1]]
                corners = np.column_stack((start, start + k, start + k + 1))
                tri = indices[corners] + offset
                owners.append(np.full(len(tri), mesh_id, dtype=np.int32))
                gloss.append(np.full(len(tri), roughness, dtype=np.float32))
                uv_tris.append(
                    uv[corners] if uv is not None else np.zeros((len(tri), 3, 2), dtype=np.float32)
                )
                triangles.append(tri)
                colors.append(np.broadcast_to(color, (len(tri), 3)))
        points.append(xyz @ xf[:3, :3] + xf[3, :3])
        offset += len(xyz)
    if not triangles:
        raise ValueError("No visible triangle meshes in the composed stage")
    return (
        np.concatenate(points),
        np.concatenate(triangles),
        np.concatenate(colors),
        np.concatenate(owners),
        np.concatenate(uv_tris),
        materials,
        np.concatenate(gloss),
    )


class Scene:
    """One immutable time sample. Rebuild after a pose, topology or material change."""

    def __init__(self, stage, time, device):
        errors = stage.GetCompositionErrors()
        if errors:
            raise ValueError("USD composition failed: " + str(errors[0]))
        self.stage, self.time, self.device = stage, time, device
        self.lighting = Lighting(stage, time, device)
        self.projected = []
        xyz, indices, colors, self.owners, self.uvs, self.materials, roughness = geometry(
            stage, time, self.projected
        )
        self.mesh = wp.Mesh(
            wp.array(xyz, dtype=wp.vec3, device=device),
            wp.array(indices.ravel(), dtype=wp.int32, device=device),
        )
        self.face_material = wp.array(self.owners, dtype=wp.int32, device=device)
        self.gloss = wp.array(roughness, dtype=float, device=device)
        self.palette = wp.array(np.maximum(colors, 0) ** 2.2, dtype=wp.vec3, device=device)
        self.triangles = len(indices)
