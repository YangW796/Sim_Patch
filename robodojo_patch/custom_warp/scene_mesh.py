import numpy as np
import warp as wp

from rendering.studio import Lighting, finish
from rendering.usd_geometry import geometry


class Scene:
    """One immutable time sample. Rebuild after a pose, topology or material change."""

    def __init__(self, stage, time, device):
        errors = stage.GetCompositionErrors()
        if errors:
            raise ValueError("USD composition failed: " + str(errors[0]))
        self.stage, self.time, self.device = stage, time, device
        self.lighting = Lighting(stage, time, device)
        self.projected = []
        xyz, indices, colors, self.owners, self.uvs, self.materials, roughness, metalness = geometry(
            stage, time, self.projected
        )
        self.mesh = wp.Mesh(
            wp.array(xyz, dtype=wp.vec3, device=device),
            wp.array(indices.ravel(), dtype=wp.int32, device=device),
        )
        self.face_material = wp.array(self.owners, dtype=wp.int32, device=device)
        self.metal = wp.array(metalness, dtype=float, device=device)
        self.gloss = wp.array(roughness, dtype=float, device=device)
        self.surfaces = wp.array(
            np.asarray([finish(p) for p, *_ in self.materials], np.int32)[self.owners],
            dtype=int,
            device=device,
        )
        self.palette = wp.array(np.maximum(colors, 0) ** 2.2, dtype=wp.vec3, device=device)
        self.alpha = wp.array([a for _, _, a in self.materials], dtype=float, device=device)
        self.triangles = len(indices)
