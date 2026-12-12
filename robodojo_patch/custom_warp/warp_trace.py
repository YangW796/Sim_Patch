"""CUDA or CPU primary visibility, metric depth and stratified shadows."""

import warp as wp

from rendering.studio import make_shader


@wp.struct
class Geometry:
    mesh: wp.uint64
    colors: wp.array(dtype=wp.vec3)
    owners: wp.array(dtype=int)
    alpha: wp.array(dtype=float)


@wp.func
def query(scene: Geometry, origin: wp.vec3, direction: wp.vec3, limit: float):
    hit = wp.mesh_query_ray(scene.mesh, origin, direction, limit)
    if hit.result:
        alpha = scene.alpha[scene.owners[hit.face]]
        if alpha >= 0.0 and alpha < 1.0:
            return hit.t, wp.vec3(alpha - 1.0, 0.0, 0.0), hit.normal
        return hit.t, scene.colors[hit.face], hit.normal
    return limit, wp.vec3(0.0), wp.vec3(0.0)


shade = make_shader(Geometry, query)


@wp.kernel
def trace(
    mesh: Geometry,
    surfaces: wp.array(dtype=int),
    window: wp.vec4,
    metal: wp.array(dtype=float),
    gloss: wp.array(dtype=float),
    eye: wp.vec3,
    right: wp.vec3,
    up: wp.vec3,
    forward: wp.vec3,
    rays: wp.array2d(dtype=wp.vec2),
    starts: wp.array2d(dtype=float),
    near: float,
    far: float,
    meters: float,
    lights: wp.array2d(dtype=wp.vec3),
    light_count: int,
    ambient: wp.vec3,
    env: wp.array2d(dtype=wp.vec3),
    rotation: wp.mat33,
    samples_axis: int,
    reflection: wp.array2d(dtype=wp.vec3),
    rgb: wp.array2d(dtype=wp.vec3),
    depth: wp.array2d(dtype=float),
    hit_id: wp.array2d(dtype=int),
    bary: wp.array2d(dtype=wp.vec2),
):
    y, x = wp.tid()
    pixel = rays[y, x]
    ray = wp.normalize(forward + right * pixel[0] + up * pixel[1])
    cosine = wp.dot(ray, forward)
    offset = wp.max(near, starts[y, x]) / cosine
    hit = wp.mesh_query_ray(mesh.mesh, eye + ray * offset, ray, far / cosine - offset)
    if hit.result:
        hit_id[y, x] = hit.face + 1
        bary[y, x] = wp.vec2(hit.u, hit.v)
        depth[y, x] = (hit.t + offset) * cosine * meters
        point = eye + ray * (hit.t + offset)
        normal = hit.normal
        diffuse, spec = shade(
            mesh,
            point,
            normal,
            ray,
            gloss[hit.face],
            surfaces[hit.face],
            window,
            metal[mesh.owners[hit.face]],
            mesh.colors[hit.face],
            meters,
            lights,
            light_count,
            ambient,
            env,
            rotation,
            samples_axis,
            x,
            y,
            y * rays.shape[1] + x,
        )
        rgb[y, x] = wp.cw_mul(mesh.colors[hit.face], diffuse)
        reflection[y, x] = spec
