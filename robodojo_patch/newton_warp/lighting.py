"""Shade Newton SensorCamera hits using its live per-world mesh BVH."""

import numpy as np
import warp as wp

from rendering.display import tone_map
from rendering.studio import filter_light, make_shader


@wp.struct
class Geometry:
    bvh: wp.uint64
    roots: wp.array(dtype=int)
    active: wp.array(dtype=wp.uint32)
    poses: wp.array(dtype=wp.transform)
    meshes: wp.array(dtype=wp.uint64)
    colors: wp.array(dtype=wp.vec3)
    world: int


@wp.func
def query(scene: Geometry, origin: wp.vec3, direction: wp.vec3, limit: float):
    closest = limit
    color = wp.vec3(0.0)
    normal = wp.vec3(0.0)
    tree = wp.bvh_query_ray(scene.bvh, origin, direction, scene.roots[scene.world])
    leaf = int(0)
    while wp.bvh_query_next(tree, leaf, closest):
        shape = int(scene.active[leaf])
        if shape >= 0:
            # VisualModel bakes scale into vertices, so distances remain metric.
            local = wp.transform_inverse(scene.poses[shape])
            hit = wp.mesh_query_ray(
                scene.meshes[shape],
                wp.transform_point(local, origin),
                wp.transform_vector(local, direction),
                closest,
            )
            if hit.result:
                closest = hit.t
                color = scene.colors[shape]
                normal = wp.transform_vector(scene.poses[shape], hit.normal)
    return closest, color, normal


shade = make_shader(Geometry, query)


@wp.kernel
def illuminate(
    geometry: Geometry,
    pose: wp.transform,
    rays: wp.array4d(dtype=wp.vec3),
    labels: wp.array2d(dtype=wp.uint32),
    normals: wp.array2d(dtype=wp.vec3),
    depth: wp.array2d(dtype=float),
    finish: wp.array(dtype=int),
    rough: wp.array(dtype=float),
    window: wp.vec4,
    metal: wp.array(dtype=float),
    samples: int,
    lights: wp.array2d(dtype=wp.vec3),
    count: int,
    ambient: wp.vec3,
    env: wp.array2d(dtype=wp.vec3),
    rotation: wp.mat33,
    ids: wp.array2d(dtype=int),
    diffuse: wp.array2d(dtype=wp.vec3),
    specular: wp.array2d(dtype=wp.vec3),
):
    y, x = wp.tid()
    shape = int(labels[y, x])
    if shape >= 0 and shape < finish.shape[0] and depth[y, x] > 0.0:
        ids[y, x] = shape + 1
        local = rays[y, x, 0, 1]
        ray = wp.transform_vector(pose, local)
        point = wp.transform_get_translation(pose) - ray * (depth[y, x] / local[2])
        d, s = shade(
            geometry,
            point,
            normals[y, x],
            ray,
            rough[shape],
            finish[shape],
            window,
            metal[shape],
            geometry.colors[shape],
            1.0,
            lights,
            count,
            ambient,
            env,
            rotation,
            samples,
            x,
            y,
            y * depth.shape[1] + x,
        )
        diffuse[y, x] = d
        specular[y, x] = s


def resolve(scene, world, pose, rays, labels, normals, depth, albedo, light, *, primary=True):
    model = scene.model
    geo = Geometry()
    geo.bvh, geo.roots = model.bvh_shapes.id, model.bvh_shapes_group_roots
    geo.active, geo.poses = model._bvh_shape_active_leaves, model.bvh_shape_world_transforms
    geo.meshes, geo.world, geo.colors = model.shape_source_ptr, world, scene.colors
    ids = wp.zeros(depth.shape, dtype=int, device=depth.device)
    d = wp.zeros(depth.shape, dtype=wp.vec3, device=depth.device)
    s = wp.zeros_like(d)
    wp.launch(
        illuminate,
        depth.shape,
        inputs=[
            geo,
            wp.transform(wp.vec3(*pose[:3]), wp.quat(*pose[3:])),
            rays,
            labels,
            normals,
            depth,
            scene.finish,
            scene.roughness,
            light.window,
            scene.metal,
            scene.samples,
            light.emitters,
            light.count,
            light.ambient,
            light.radiance,
            light.rotation,
            ids,
            d,
            s,
        ],
        device=depth.device,
    )
    if primary:
        tmp, glint = wp.zeros_like(d), wp.zeros_like(d)
        for dx, dy in ((1, 0), (0, 1)):
            wp.launch(
                filter_light,
                depth.shape,
                inputs=[ids, scene.identity, depth, d, s, dx, dy, tmp, glint],
                device=depth.device,
            )
            d, tmp, s, glint = tmp, d, glint, s
    linear = (albedo.astype(np.float32) / 255) ** 2.2 * d.numpy() + s.numpy()
    return tone_map(linear)
