"""CUDA or CPU primary visibility, metric depth and stratified shadows."""

import warp as wp


@wp.kernel
def trace(
    mesh: wp.uint64,
    colors: wp.array(dtype=wp.vec3),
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
    light: wp.vec3,
    light_u: wp.vec3,
    light_v: wp.vec3,
    samples_axis: int,
    area_light: int,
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
    hit = wp.mesh_query_ray(mesh, eye + ray * offset, ray, far / cosine - offset)
    if hit.result:
        hit_id[y, x] = hit.face + 1
        bary[y, x] = wp.vec2(hit.u, hit.v)
        depth[y, x] = (hit.t + offset) * cosine * meters
        point = eye + ray * (hit.t + offset)
        normal = hit.normal
        if wp.dot(normal, ray) > 0.0:
            normal = -normal
        epsilon = 0.0002 / meters
        # Distribute each pixel's rays over the emitting rectangle. Fixed emitter
        # positions produce several sharp silhouettes behind tall blockers.
        irradiance = wp.float32(0.0)
        specular = wp.float32(0.0)
        count = wp.int32(1)
        if area_light:
            count = 4
        rng = wp.rand_init(3917, y * rays.shape[1] + x)
        for i in range(count):
            sample_light = light
            if area_light:
                u = (float(x % samples_axis + (i % 2) * samples_axis) + wp.randf(rng)) / float(
                    2 * samples_axis
                ) - 0.5
                v = (float(y % samples_axis + (i // 2) * samples_axis) + wp.randf(rng)) / float(
                    2 * samples_axis
                ) - 0.5
                sample_light = light + light_u * u + light_v * v
            to_light = sample_light - point
            light_ray = wp.normalize(to_light)
            shadow = wp.mesh_query_ray(
                mesh, point + normal * epsilon, light_ray, wp.max(epsilon, wp.length(to_light) - epsilon)
            )
            if not shadow.result:
                if gloss[hit.face] >= 0.0:
                    roughness = wp.max(0.08, gloss[hit.face])
                    halfway = wp.normalize(light_ray - ray)
                    specular += wp.pow(wp.max(0.0, wp.dot(normal, halfway)), 2.0 / (roughness * roughness))
                irradiance += wp.max(0.0, wp.dot(normal, light_ray))
        shade = 0.50 + 0.50 * irradiance / float(count)
        reflected = wp.float32(0.0)
        if gloss[hit.face] >= 0.0:
            grazing = wp.pow(1.0 - wp.abs(wp.dot(normal, ray)), 5.0)
            reflected = 0.24 * specular / float(count) + (0.025 + 0.12 * grazing) * (
                0.35 + 0.65 * wp.abs(normal[2])
            )
        rgb[y, x] = colors[hit.face] * shade + wp.vec3(reflected, reflected, reflected)
