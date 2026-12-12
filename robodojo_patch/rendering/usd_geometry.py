"""Shared USD mesh triangulation, material subsets and UV extraction."""

import numpy as np
from pxr import Usd, UsdGeom, UsdShade

from .surface import surface, uv_corners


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


def geometry(stage, time, projected, prims=None, vertex_offsets=None):
    points, triangles, colors = [], [], []
    owners, uv_tris, materials = [], [], []
    gloss, metalness = [], []
    offset = 0
    cache = UsdGeom.XformCache(time)
    if prims is None:
        prims = Usd.PrimRange.Stage(stage, Usd.TraverseInstanceProxies())
    for prim in prims:
        if not prim.IsA(UsdGeom.Mesh):
            continue
        mesh = UsdGeom.Mesh(prim)
        if mesh.ComputeVisibility(time) == "invisible" or mesh.ComputePurpose() not in ("default", "render"):
            continue
        xyz = np.asarray(mesh.GetPointsAttr().Get(time), dtype=np.float64)
        if not xyz.size or xyz.ndim != 2:
            continue
        if vertex_offsets is not None:
            vertex_offsets[str(prim.GetPath())] = offset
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
            metal = 0.0
            material = UsdShade.MaterialBindingAPI(section).ComputeBoundMaterial()[0]
            if material:
                for shader in material.GetPrim().GetChildren():
                    for key in ("metallic", "metallic_constant", "metallic_factor"):
                        attr = shader.GetAttribute("inputs:" + key)
                        if attr and attr.Get(time) is not None:
                            metal = float(np.clip(attr.Get(time), 0, 1))
                            break
                    for key in ("reflection_roughness_constant", "roughness", "roughness_factor"):
                        attr = shader.GetAttribute("inputs:" + key)
                        if attr and attr.Get(time) is not None:
                            roughness = float(np.clip(attr.Get(time), 0.12, 1.0))
                            break
            metalness.append(metal)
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
        np.asarray(metalness, np.float32),
    )
