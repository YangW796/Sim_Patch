"""Render a calibrated camera against an immutable scene."""

import numpy as np
import warp as wp
from PIL import Image
from pxr import Gf, UsdGeom

from rendering.display import display_rgb, tone_map
from rendering.studio import filter_light
from rendering.surface import shade_hits
from rendering.usd_dome import fill_environment

from .warp_trace import Geometry, trace


def render_view(scene, xf, slopes, near, far, supersample, target=None, masks=None, metadata=None):
    stage, time, device = scene.stage, scene.time, scene.device
    height, width = slopes.shape[:2]
    native = (width // supersample, height // supersample)
    mesh, gloss, palette = scene.mesh, scene.gloss, scene.palette
    geometry = Geometry()
    geometry.owners, geometry.alpha = scene.face_material, scene.alpha
    geometry.mesh, geometry.colors = mesh.id, palette
    owners, uvs, materials = scene.owners, scene.uvs, scene.materials
    axes = [wp.vec3(*xf.TransformDir(Gf.Vec3d(*axis))) for axis in ((1, 0, 0), (0, 1, 0), (0, 0, -1))]
    lights = scene.lighting
    meters = UsdGeom.GetStageMetersPerUnit(stage)
    if metadata is not None:
        metadata.update(lighting=lights.report, rgb_samples=supersample**2)

    def layer(ray_slopes, starts, sample_axis, audit_target, primary=False):
        shape = starts.shape
        rgb = wp.zeros(shape, dtype=wp.vec3, device=device)
        reflection = wp.zeros_like(rgb)
        depth = wp.zeros(shape, dtype=float, device=device)
        hits = wp.zeros(shape, dtype=int, device=device)
        bary = wp.zeros(shape, dtype=wp.vec2, device=device)
        wp.launch(
            trace,
            shape,
            inputs=[
                geometry,
                scene.surfaces,
                lights.window,
                scene.metal,
                gloss,
                wp.vec3(*xf.ExtractTranslation()),
                *axes,
                wp.array(ray_slopes, dtype=wp.vec2, device=device),
                wp.array(starts, dtype=float, device=device),
                near,
                far,
                meters,
                lights.emitters,
                lights.count,
                lights.ambient,
                lights.radiance,
                lights.rotation,
                sample_axis,
                reflection,
                rgb,
                depth,
                hits,
                bary,
            ],
            device=device,
        )
        if primary:
            tmp, highlights = wp.empty_like(rgb), wp.empty_like(rgb)
            for dx, dy in ((1, 0), (0, 1)):
                wp.launch(
                    filter_light,
                    shape,
                    inputs=[hits, scene.face_material, depth, rgb, reflection, dx, dy, tmp, highlights],
                    device=device,
                )
                tmp, rgb = rgb, tmp
                highlights, reflection = reflection, highlights
        image = rgb.numpy()
        hit_ids = hits.numpy()
        if primary and metadata is not None:
            i = supersample // 2
            centers = hit_ids[i::supersample, i::supersample]
            face_ids = centers[centers != 0] - 1
            surfaces = np.bincount(owners[face_ids], minlength=len(materials))
            particle_hits = {}
            for n, (path, *_) in zip(surfaces, materials):
                if "/garment/" in path or path.endswith("/Isosurface"):
                    particle_hits[path] = particle_hits.get(path, 0) + int(n)
            metadata["particle_pixels"] = particle_hits
            metadata["visible_table_mesh_pixels"] = int(
                sum(n for n, (path, *_) in zip(surfaces, materials) if "/Table/" in path)
            )
        alpha = np.ones(shape, dtype=np.float32)
        mask = shade_hits(image, hit_ids, bary.numpy(), owners, uvs, materials, audit_target, alpha)
        image += reflection.numpy()
        tone_map(image)
        background = fill_environment(image, hit_ids == 0, ray_slopes, xf, stage, time)
        return image, depth.numpy(), mask, alpha, background

    image, depths, mask, alpha, background = layer(
        slopes, np.zeros((height, width), np.float32), supersample, target, True
    )
    if metadata is not None:
        metadata.update(background, camera_world=np.asarray(xf).tolist())
    # Keep first-hit geometry for depth and object IDs. Composite the authored
    # tint and decal coverage along the original camera ray for RGB only.
    yy, xx = np.nonzero(alpha < 1)
    trans = 1 - alpha[yy, xx]
    starts = depths[yy, xx] / meters
    image[yy, xx] *= alpha[yy, xx, None]
    for _ in range(16):
        if not len(yy):
            break
        back, z, _, opacity, _ = layer(slopes[yy, xx][None], (starts + 1e-5 / meters)[None], 1, None)
        image[yy, xx] += (trans * opacity[0])[:, None] * back[0]
        trans *= 1 - opacity[0]
        keep = trans > 0.002
        yy, xx, trans, starts = yy[keep], xx[keep], trans[keep], z[0, keep] / meters
    color = (255 * np.clip(image, 0, 1)).astype(np.uint8)
    if supersample > 1:
        color = np.asarray(Image.fromarray(color).resize(native, Image.Resampling.LANCZOS))
        i = supersample // 2
        mask = mask[i::supersample, i::supersample]
        depths = depths[i::supersample, i::supersample]
    if masks is not None:
        masks.append(mask)
    return display_rgb(color), depths, scene.triangles
