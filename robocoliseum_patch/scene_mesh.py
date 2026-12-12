"""Flatten visible USD geometry and its face-material bindings once per snapshot."""

import numpy as np
from pxr import Usd, UsdGeom, UsdShade
import warp as wp
from surface import surface, uv_corners


def geometry(stage, time):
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
            if uv is None:
                texture = None
            mesh_id = len(materials)
            materials.append((str(prim.GetPath()), texture, opacity))
            if texture:
                color = (1.0, 1.0, 1.0)
            roughness = -1.0
            material = UsdShade.MaterialBindingAPI(section).ComputeBoundMaterial()[0]
            if material and str(prim.GetPath()).startswith("/robot/"):
                for shader in material.GetPrim().GetChildren():
                    attr = shader.GetAttribute("inputs:reflection_roughness_constant")
                    if attr and attr.Get(time) is not None:
                        roughness = float(attr.Get(time))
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
        xyz, indices, colors, self.owners, self.uvs, self.materials, roughness = geometry(stage, time)
        self.mesh = wp.Mesh(
            wp.array(xyz, dtype=wp.vec3, device=device),
            wp.array(indices.ravel(), dtype=wp.int32, device=device),
        )
        self.gloss = wp.array(roughness, dtype=float, device=device)
        self.palette = wp.array(colors, dtype=wp.vec3, device=device)
        self.triangles = len(indices)
