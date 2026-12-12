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
        origin = point + normal * epsilon
        rng = wp.rand_init(3917, y * rays.shape[1] + x)
        # Short hemisphere rays attenuate indirect light at contact, in physical units.
        occlusion = wp.float32(0.0)
        for j in range(3):
            bounce = wp.normalize(normal + wp.sample_unit_sphere_surface(rng))
            blocker = wp.mesh_query_ray(mesh, origin, bounce, 0.10 / meters)
            if blocker.result:
                occlusion += (1.0 - blocker.t * meters / 0.10) / 3.0
        ao = wp.max(0.1, 1.0 - 1.45 * occlusion)
        rough = gloss[hit.face]
        grazing = wp.pow(1.0 - wp.abs(wp.dot(normal, ray)), 5.0)
        diffuse = ambient * (ao * (0.72 + 0.28 * normal[2]))
        spec = ambient * (ao * (0.007 + 0.14 * grazing) * (1.0 - rough))
        reflected = rotation * (ray - 2.0 * wp.dot(ray, normal) * normal)
        u0 = 31.5 + wp.atan2(reflected[0], -reflected[2]) * 10.185916
        v0 = wp.clamp(wp.acos(wp.clamp(reflected[1], -1.0, 1.0)) * 10.185916 - 0.5, 0.0, 30.99999)
        x0 = (int(wp.floor(u0)) + 64) % 64
        x1 = (x0 + 1) % 64
        y0 = int(v0)
        fx = u0 - wp.floor(u0)
        sky = wp.lerp(
            wp.lerp(env[y0, x0], env[y0, x1], fx),
            wp.lerp(env[y0 + 1, x0], env[y0 + 1, x1], fx),
            v0 - float(y0),
        )
        spec += sky * (ao * (0.024 + 0.36 * grazing) * (1.0 - rough) * (0.3 + 0.7 * wp.max(0.0, normal[2])))
        for k in range(light_count):
            center = lights[k, 0]
            axis_u = lights[k, 1]
            axis_v = lights[k, 2]
            power = lights[k, 3]
            count = wp.int32(1)
            if wp.length(axis_u) > 0.0:
                count = 4
            for i in range(count):
                u = (float(x % samples_axis + (i % 2) * samples_axis) + wp.randf(rng)) / float(
                    2 * samples_axis
                ) - 0.5
                v = (float(y % samples_axis + (i // 2) * samples_axis) + wp.randf(rng)) / float(
                    2 * samples_axis
                ) - 0.5
                delta = center + axis_u * u + axis_v * v - point
                distance = wp.length(delta)
                direction = wp.normalize(delta)
                ndotl = wp.dot(normal, direction)
                if ndotl > 0.0:
                    shadow = wp.mesh_query_ray(mesh, origin, direction, wp.max(epsilon, distance - epsilon))
                    if not shadow.result:
                        falloff = 2.2 / wp.max(0.5, distance * distance * meters * meters)
                        energy = power * (falloff * ndotl / float(count))
                        diffuse += energy * 1.58
                        half_dir = wp.normalize(direction - ray)
                        exponent = 2.0 / (rough * rough * rough)
                        lobe = wp.pow(wp.max(0.0, wp.dot(normal, half_dir)), exponent)
                        spec += energy * ((0.04 + 0.35 * grazing) * (exponent + 2.0) * 0.125 * lobe)
        rgb[y, x] = wp.cw_mul(colors[hit.face], diffuse)
        reflection[y, x] = spec


@wp.kernel
def filter_light(
    hit_ids: wp.array2d(dtype=int),
    owners: wp.array(dtype=int),
    depth: wp.array2d(dtype=float),
    diffuse: wp.array2d(dtype=wp.vec3),
    specular: wp.array2d(dtype=wp.vec3),
    dx: int,
    dy: int,
    result: wp.array2d(dtype=wp.vec3),
    highlights: wp.array2d(dtype=wp.vec3),
):
    # Filter only lighting, before texturing. Never average across materials or depth edges.
    y, x = wp.tid()
    face = hit_ids[y, x] - 1
    if face >= 0:
        weight = wp.float32(0.0)
        rgb = wp.vec3(0.0)
        spec = wp.vec3(0.0)
        for i in range(-5, 6):
            a = wp.clamp(y + dy * i, 0, depth.shape[0] - 1)
            b = wp.clamp(x + dx * i, 0, depth.shape[1] - 1)
            other = hit_ids[a, b] - 1
            if other >= 0:
                if owners[face] == owners[other]:
                    delta = (depth[a, b] - depth[y, x]) * 130.0
                    w = float(6 - wp.abs(i)) / (1.0 + delta * delta)
                    rgb += diffuse[a, b] * w
                    spec += specular[a, b] * w
                    weight += w
        result[y, x] = rgb / weight
        highlights[y, x] = spec / weight
