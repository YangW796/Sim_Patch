"""Batched Newton visual model for native USD snapshots. PhysX owns all motion."""

import hashlib
import json
import os
import time
from collections import defaultdict

import newton
import numpy as np
import warp as wp
from newton.sensors import SensorCamera
from PIL import Image
from pxr import Gf, Usd, UsdGeom

from rendering.camera_rays import pinhole
from rendering.deformation import dynamic
from rendering.display import display_rgb
from rendering.studio import Lighting, bounce_color, finish
from rendering.surface import TextureCache
from rendering.usd_dome import fill_environment
from rendering.usd_geometry import geometry

from . import lighting
from .deform import Surfaces


def pose(matrix, origin):
    rigid = matrix.RemoveScaleShear()
    q = rigid.ExtractRotationQuat()
    return (*(np.asarray(rigid.ExtractTranslation()) - origin), *q.GetImaginary(), q.GetReal())


def worlds(stage):
    groups = defaultdict(list)
    shared = []
    for prim in Usd.PrimRange.Stage(stage, Usd.TraverseInstanceProxies()):
        if not prim.IsA(UsdGeom.Mesh):
            continue
        path = str(prim.GetPath())
        if path.startswith("/World/envs/env_"):
            groups[int(path.split("/")[3][4:])].append(prim)
        elif path.startswith("/Particle_Attribute/env_"):
            groups[int(path.split("/")[2][4:])].append(prim)
        else:
            shared.append(prim)
    return {i: shared + groups[i] for i in sorted(groups)} or {0: shared}


class VisualModel:
    def __init__(self, stage, device):
        if abs(UsdGeom.GetStageMetersPerUnit(stage) - 1) > 1e-6:
            raise ValueError("RoboDojo expects a meter stage")
        self.stage = stage
        builder = newton.ModelBuilder()
        textures = TextureCache()
        texture_ids = {}
        self.world_ids = {}
        self.paths = []
        self.origins = {}
        self.body_origins = []
        self.lights = {}
        roughness, colors_linear, metals = [], [], []
        self.surfaces = Surfaces()
        self.report = dict(lighting={}, display="luma-v1", bindings=[], projected_uv=[])
        cache = UsdGeom.XformCache()
        for env_id, prims in worlds(stage).items():
            self.world_ids[env_id] = len(self.world_ids)
            env = stage.GetPrimAtPath(f"/World/envs/env_{env_id}")
            origin = (
                np.asarray(cache.GetLocalToWorldTransform(env).ExtractTranslation()) if env else np.zeros(3)
            )
            self.origins[env_id] = origin
            self.lights[env_id] = Lighting(stage, Usd.TimeCode.Default(), device, env_id, origin)
            self.report["lighting"][env_id] = self.lights[env_id].report
            builder.begin_world()
            offsets = {}
            xyz, tri, colors, owners, uv, materials, rough, metalness = geometry(
                stage, Usd.TimeCode.Default(), self.report["projected_uv"], prims, offsets
            )
            for j, (path, texture, alpha) in enumerate(materials):
                idx = np.flatnonzero(owners == j)
                if not len(idx):
                    continue
                prim = stage.GetPrimAtPath(path)
                xf = cache.GetLocalToWorldTransform(prim).RemoveScaleShear()
                inv = np.asarray(xf.GetInverse())
                # Bake scale and UV seams into the mesh, keep only the rigid pose dynamic.
                points = xyz[tri[idx].ravel()] @ inv[:3, :3] + inv[3, :3]
                pixels = (
                    textures.read(texture, False, "/Table/" in path or "/Ground/" in path)[0]
                    if texture
                    else None
                )
                mesh = newton.Mesh(
                    points.astype("f"),
                    np.arange(len(points), dtype=np.int32),
                    compute_inertia=False,
                    texture=pixels,
                    uvs=uv[idx].reshape(-1, 2) if texture and not path.endswith("/Isosurface") else None,
                    roughness=float(rough[idx[0]]),
                )
                if texture:
                    # Newton 1.9 samples only 1024 bytes. Atlas glyphs often collide.
                    # Seed its lazy cache before ModelBuilder deduplicates any meshes.
                    texture_key = (texture, pixels.shape)
                    if texture_key not in texture_ids:
                        array = np.ascontiguousarray(pixels)
                        digest = hashlib.sha256(array).digest()
                        texture_ids[texture_key] = hash((array.shape, array.dtype.str, digest))
                    mesh._texture_hash = texture_ids[texture_key]
                p = pose(xf, origin)
                self.body_origins.append(origin)
                body = builder.add_body(
                    is_kinematic=True, xform=wp.transform(wp.vec3(*p[:3]), wp.quat(*p[3:]))
                )
                shape = builder.add_shape_mesh(
                    body=body, mesh=mesh, color=tuple(np.clip(colors[idx[0]], 0, 1))
                )
                if shape != body or shape != len(self.paths):
                    raise RuntimeError("Expected one visual shape per body in path order")
                if dynamic(path):
                    self.surfaces.bind(shape, path, tri[idx].ravel() - offsets[path])
                metals.append(metalness[j])
                roughness.append(rough[idx[0]])
                colors_linear.append(bounce_color(colors[idx[0]], alpha))
                self.paths.append(path)
                self.report["bindings"].append(dict(mesh=path, texture=texture, opacity=float(alpha)))
            builder.end_world()
        self.model = builder.finalize(device=device, skip_validation_inertia=True)
        self.state = self.model.state()
        config = SensorCamera.RenderConfig(
            enable_textures=True, enable_shadows=False, enable_backface_culling=False
        )
        self.camera = SensorCamera(self.model, backend="warp", default_render_config=config)
        # Negative opacity denotes a texture mask, not uniform transmission.
        self.opacity = np.array(
            [b["opacity"] if b["opacity"] >= 0 else 1.0 for b in self.report["bindings"]], np.float32
        )
        self.rays = {}
        self.samples = int(os.getenv("DOJO_NEWTON_SSAA", "1" if str(device) == "cpu" else "3"))
        if self.samples not in (1, 3):
            raise ValueError("DOJO_NEWTON_SSAA must be 1 or 3")
        self.report["rgb_samples"] = self.samples**2
        self.identity = wp.array(np.arange(len(self.paths), dtype=np.int32), device=device)
        self.finish = wp.array([finish(p) for p in self.paths], dtype=int, device=device)
        self.metal = wp.array(metals, dtype=float, device=device)
        self.roughness = wp.array(roughness, dtype=float, device=device)
        self.colors = wp.array(colors_linear, dtype=wp.vec3, device=device)

    def sync(self, root, matrices):
        if matrices.shape != (len(self.paths), 4, 4) or not np.isfinite(matrices).all():
            raise ValueError("Invalid rigid transform batch")
        poses = [
            pose(Gf.Matrix4d(matrix.tolist()), origin)
            for matrix, origin in zip(matrices, self.body_origins, strict=True)
        ]
        self.state.body_q.assign(np.asarray(poses, dtype=np.float32))
        if self.surfaces.bindings:
            self.surfaces.update(root, matrices, self.state, self.model)
        else:
            self.model.bvh_refit_shapes(self.state)

    def capture(self, root, specs, device):
        batches = defaultdict(list)
        for i, spec in enumerate(specs):
            k = np.asarray(spec["K"])
            calibration = (*spec["size"], k[0, 0], k[1, 1], k[0, 2], k[1, 2])
            batches[calibration].append(i)
        scale = self.samples
        # Bound temporary G-buffer memory even for many identical worlds.
        for key, group in batches.items():
            stride = max(1, 6000000 // (key[0] * key[1] * scale**2))
            for start in range(0, len(group), stride):
                self._capture_batch(root, specs, device, key, group[start : start + stride])
        return len(batches)

    def _capture_batch(self, root, specs, device, key, ids):
        scale = self.samples
        w, h = key[0] * scale, key[1] * scale
        center = slice(scale // 2, None, scale)
        if key not in self.rays:
            slopes = pinhole(*key, scale)
            rays = np.zeros((h, w, 1, 2, 3), np.float32)
            rays[:, :, 0, 1, :2] = slopes
            rays[:, :, 0, 1, 2] = -1
            rays[:, :, 0, 1] /= np.linalg.norm(rays[:, :, 0, 1], axis=-1, keepdims=True)
            self.rays[key] = wp.array(rays, dtype=wp.vec3, device=device)
        poses = [
            pose(
                Gf.Matrix4d(np.array(specs[i]["pose"]).T.tolist()),
                self.origins[specs[i].get("scene_id") or 0],
            )
            for i in ids
        ]
        worlds = [self.world_ids[specs[i].get("scene_id") or 0] for i in ids]
        labels, normals, depth, rgb = self._gbuffer(
            wp.array(np.asarray(poses, "f"), dtype=wp.transform, device=device),
            wp.array(worlds, dtype=wp.int32, device=device),
            self.rays[key],
        )
        z = depth.numpy()
        indices = labels.numpy()
        for n, i in enumerate(ids):
            near, far = specs[i]["clip"]
            first = z[n, center, center]
            valid = (first >= near) & (first <= far)
            image = lighting.resolve(
                self,
                worlds[n],
                poses[n],
                self.rays[key],
                labels[n],
                normals[n],
                depth[n],
                rgb[n],
                self.lights[specs[i].get("scene_id") or 0],
            )
            self._composite(image, indices[n], z[n], poses[n], worlds[n], specs[i], key, device)
            image = (255 * np.clip(image, 0, 1)).astype(np.uint8)
            if scale > 1:
                image = np.asarray(Image.fromarray(image).resize(key[:2], Image.Resampling.LANCZOS))
            np.savez(root / f"{i}.npz", rgb=display_rgb(image), depth=np.where(valid, first, 0.0))
            hits = self.surfaces.visible(indices[n, center, center], valid) if self.surfaces.bindings else {}
            (root / f"{i}.json").write_text(json.dumps(hits))

    def _gbuffer(self, transforms, worlds, rays):
        views = len(transforms)
        h, w = rays.shape[:2]
        normals = self.camera.allocate_image_normal(views, w, h)
        color = self.camera.allocate_image_albedo(views, w, h)
        depth = self.camera.allocate_image_depth_forward(views, w, h)
        labels = self.camera.allocate_image_shape_index(views, w, h)
        self.camera.update(
            self.state,
            transforms,
            rays,
            world_indices=worlds,
            albedo_image=color,
            normal_image=normals,
            forward_depth_image=depth,
            shape_index_image=labels,
        )
        rgb = color.numpy().view(np.uint8).reshape(views, h, w, 4)[..., :3]
        return labels, normals, depth, rgb

    def _composite(self, image, labels, depth, pose, world, spec, key, device):
        """Trace only transmitted samples, without overwriting primary RGB-D buffers."""
        slopes = pinhole(*key, self.samples)
        xf = Gf.Matrix4d(np.asarray(spec["pose"]).T.tolist()).RemoveScaleShear()
        time = Usd.TimeCode.Default()

        def coverage(ids, z):
            missed = (ids >= len(self.opacity)) | (z <= 0) | (z > spec["clip"][1])
            a = self.opacity[np.minimum(ids, len(self.opacity) - 1)]
            a[missed] = 1
            return a, missed

        alpha, missed = coverage(labels, depth)
        image[missed] = 0
        fill_environment(image, missed, slopes, xf, self.stage, time)
        y, x = np.nonzero(alpha < 1)
        if not len(y):
            return
        trans = 1 - alpha[y, x]
        image[y, x] *= alpha[y, x, None]
        start = depth[y, x]
        transforms = wp.array(np.asarray([pose], "f"), dtype=wp.transform, device=device)
        worlds = wp.array([world], dtype=wp.int32, device=device)
        light = self.lights[spec.get("scene_id") or 0]
        for _ in range(16):
            # A sparse 1 x N ray bundle. Forward depth includes the origin offset.
            count = len(y)
            coords = slopes[y, x]
            bundle = np.empty((1, count, 1, 2, 3), np.float32)
            direction = bundle[0, :, 0, 1]
            direction[:, :2] = coords
            direction[:, 2] = -1
            bundle[0, :, 0, 0] = direction * (start[:, None] + 1e-5)
            direction /= np.linalg.norm(direction, axis=1, keepdims=True)
            rays = wp.array(bundle, dtype=wp.vec3, device=device)
            ids, normals, z, albedo = self._gbuffer(transforms, worlds, rays)
            back = lighting.resolve(
                self, world, pose, rays, ids[0], normals[0], z[0], albedo[0], light, primary=False
            )[0]
            distances = z.numpy()[0, 0]
            opacity, missed = coverage(ids.numpy()[0, 0], distances)
            back[missed] = 0
            fill_environment(back, missed, coords, xf, self.stage, time)
            image[y, x] += (trans * opacity)[:, None] * back
            trans *= 1 - opacity
            keep = trans > 0.002
            if not keep.any():
                break
            y, x, trans, start = y[keep], x[keep], trans[keep], distances[keep]


class Renderer:
    def __init__(self):
        self.scene = None

    def __call__(self, root, device):
        start = time.perf_counter()
        views = json.loads((root / "views.json").read_text())
        cold = self.scene is None
        if cold:
            stage = Usd.Stage.Open(str(root / "scene.usdc"))
            if stage.GetCompositionErrors():
                raise ValueError(str(stage.GetCompositionErrors()[0]))
            self.scene = VisualModel(stage, device)
            (root / "rigid_paths.json").write_text(json.dumps(self.scene.paths))
        else:
            self.scene.sync(root, np.load(root / "transforms.npy"))
        ready = time.perf_counter()
        batches = self.scene.capture(root, views, device)
        (root / "materials.json").write_text(json.dumps(self.scene.report))
        print(
            "Newton",
            device,
            "cold",
            cold,
            "views",
            len(views),
            "batches",
            batches,
            "scene_s",
            ready - start,
            "capture_s",
            time.perf_counter() - ready,
            flush=True,
        )
