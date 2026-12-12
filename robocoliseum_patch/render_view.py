"""Render a calibrated camera against an immutable scene."""

import numpy as np
from PIL import Image
from pxr import Gf, UsdGeom, UsdLux
import warp as wp
from dome import fill_environment
from surface import shade_hits
from warp_trace import trace


def render_view(scene, xf, slopes, near, far, supersample, target=None, masks=None, metadata=None):
    stage, time, device = scene.stage, scene.time, scene.device
    height, width = slopes.shape[:2]
    native = (width // supersample, height // supersample)
    mesh, gloss, palette = scene.mesh, scene.gloss, scene.palette
    owners, uvs, materials = scene.owners, scene.uvs, scene.materials
    axes = [wp.vec3(*xf.TransformDir(Gf.Vec3d(*axis))) for axis in ((1, 0, 0), (0, 1, 0), (0, 0, -1))]
    cache = UsdGeom.XformCache(time)
    eye = xf.ExtractTranslation()
    candidates = []
    for prim in stage.Traverse():
        if prim.GetTypeName() not in ("RectLight", "SphereLight", "DiskLight", "CylinderLight"):
            continue
        if UsdGeom.Imageable(prim).ComputeVisibility(time) == "invisible":
            continue
        if (UsdLux.LightAPI(prim).GetIntensityAttr().Get(time) or 0) <= 0:
            continue
        position = cache.GetLocalToWorldTransform(prim).ExtractTranslation()
        candidates.append(((position - eye).GetLength(), str(prim.GetPath()), position))
    meters = UsdGeom.GetStageMetersPerUnit(stage)
    light_u = light_v = Gf.Vec3d(0)
    if candidates:
        _, source, light = min(candidates, key=lambda c: c[0])
        prim = stage.GetPrimAtPath(source)
        if prim.IsA(UsdLux.RectLight):
            rect = UsdLux.RectLight(prim)
            emitter = cache.GetLocalToWorldTransform(prim)
            light_u = emitter.TransformDir(Gf.Vec3d(rect.GetWidthAttr().Get(time), 0, 0))
            light_v = emitter.TransformDir(Gf.Vec3d(0, rect.GetHeightAttr().Get(time), 0))
    else:
        source = "camera-relative fill"
        light = eye + xf.TransformDir(Gf.Vec3d(-0.45, 0.6, -0.3)) / meters
    area_light = int(light_u.GetLength() > 0 and light_v.GetLength() > 0)
    if metadata is not None:
        metadata.update(
            light_source=source,
            light_position=list(light),
            rgb_samples=supersample**2,
            shadow_samples=supersample**2 * (4 if area_light else 1),
            shadow_sampling="stratified-jitter-v1" if area_light else "point",
        )

    def layer(ray_slopes, starts, sample_axis, audit_target, primary=False):
        shape = starts.shape
        rgb = wp.zeros(shape, dtype=wp.vec3, device=device)
        depth = wp.zeros(shape, dtype=float, device=device)
        hits = wp.zeros(shape, dtype=int, device=device)
        bary = wp.zeros(shape, dtype=wp.vec2, device=device)
        wp.launch(
            trace,
            shape,
            inputs=[
                mesh.id,
                palette,
                gloss,
                wp.vec3(*xf.ExtractTranslation()),
                *axes,
                wp.array(ray_slopes, dtype=wp.vec2, device=device),
                wp.array(starts, dtype=float, device=device),
                near,
                far,
                meters,
                wp.vec3(*light),
                wp.vec3(*light_u),
                wp.vec3(*light_v),
                sample_axis,
                area_light,
                rgb,
                depth,
                hits,
                bary,
            ],
            device=device,
        )
        image = rgb.numpy()
        hit_ids = hits.numpy()
        if primary and metadata is not None:
            i = supersample // 2
            centers = hit_ids[i::supersample, i::supersample]
            face_ids = centers[centers != 0] - 1
            surfaces = np.bincount(owners[face_ids], minlength=len(materials))
            metadata["visible_table_mesh_pixels"] = int(
                sum(
                    n
                    for n, (path, *_) in zip(surfaces, materials)
                    if "table" in path.lower().split("/objects/")[-1] and "/objects/" in path.lower()
                )
            )
        background = fill_environment(image, hit_ids == 0, ray_slopes, xf, stage, time)
        alpha = np.ones(shape, dtype=np.float32)
        mask = shade_hits(image, hit_ids, bary.numpy(), owners, uvs, materials, audit_target, alpha)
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
    return color, depths, scene.triangles
