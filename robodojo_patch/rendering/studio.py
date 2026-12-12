"""Shared linear lighting. Each renderer supplies its own world-space ray queries."""

import numpy as np
import warp as wp

from .usd_lights import read_lights


class Lighting:
    def __init__(self, stage, time, device, env_id=None, origin=0):
        lights, ambient, env, rotation, self.report = read_lights(stage, time, env_id)
        exposure = self.report["exposure"]
        self.report.update(shadow_samples=4, contact_samples=4, glossy_bounces=1)
        self.window = wp.vec4(0.0)
        if "window" in self.report:
            aperture = self.report["window"]
            center = np.asarray(aperture["center"]) - origin
            self.window = wp.vec4(*center[:2], *(np.asarray(aperture["extent"])[:2] * 0.5))
        self.ambient = wp.vec3(*ambient)
        self.count = len(lights)
        data = np.asarray(lights or [np.zeros((4, 3))], dtype=np.float32)
        data[:, 0] -= origin
        data[:, 3] *= exposure
        self.emitters = wp.array(data, dtype=wp.vec3, device=device)
        self.rotation = wp.mat33(*rotation.flatten())
        self.radiance = wp.array(env * exposure, dtype=wp.vec3, device=device)


def bounce_color(color, alpha):
    """Encode glass transmission in negative R, outside the linear RGB gamut."""
    if 0 <= alpha < 1:
        return (alpha - 1, 0, 0)
    return np.maximum(color, 0) ** 2.2


def finish(path):
    """Identify authored support surfaces, excluding other room props."""
    parts = path.lower().split("/")
    if "ground" in parts or "floor" in parts or "floor_bottom" in parts[-1]:
        return 2
    if "table" in parts:
        return 1
    return 0


@wp.func
def sky_color(env: wp.array2d(dtype=wp.vec3), direction: wp.vec3, level: int):
    height = env.shape[0] // 2
    scale = float(height) / wp.pi
    u = (wp.pi + wp.atan2(direction[0], -direction[2])) * scale - 0.5
    v = wp.clamp(wp.acos(wp.clamp(direction[1], -1.0, 1.0)) * scale - 0.5, 0.0, float(height) - 1.001)
    x = (int(wp.floor(u)) + env.shape[1]) % env.shape[1]
    b = (x + 1) % env.shape[1]
    y = int(v) + height * level
    f = u - wp.floor(u)
    return wp.lerp(
        wp.lerp(env[y, x], env[y, b], f), wp.lerp(env[y + 1, x], env[y + 1, b], f), v - wp.floor(v)
    )


def make_shader(scene_type, query):
    """Specialize secondary rays for the backend's own acceleration structure."""

    @wp.func
    def shade(
        scene: scene_type,
        point: wp.vec3,
        normal: wp.vec3,
        ray: wp.vec3,
        rough: float,
        surface: int,
        window: wp.vec4,
        metal: float,
        base: wp.vec3,
        meters: float,
        lights: wp.array2d(dtype=wp.vec3),
        light_count: int,
        ambient: wp.vec3,
        env: wp.array2d(dtype=wp.vec3),
        rotation: wp.mat33,
        samples_axis: int,
        x: int,
        y: int,
        seed: int,
    ):
        if wp.dot(normal, ray) > 0.0:
            normal = -normal
        epsilon = 0.0002 / meters
        origin = point + normal * epsilon
        rng = wp.rand_init(3917, seed)
        occlusion = float(0.0)
        for j in range(4):
            bounce = wp.normalize(normal + wp.sample_unit_sphere_surface(rng))
            distance, _color, _axis = query(scene, origin, bounce, 0.22 / meters)
            occlusion += (1.0 - distance * meters / 0.22) * 0.25
        ao = wp.clamp(1.0 - 2.0 * occlusion, 0.08, 1.0)
        grazing = wp.pow(1.0 - wp.abs(wp.dot(normal, ray)), 5.0)
        diffuse = ambient * (ao * (0.58 + 0.32 * normal[2]))
        mirror = ray - 2.0 * wp.dot(ray, normal) * normal
        sky = sky_color(env, rotation * mirror, 1)
        spec = ambient * (ao * (0.004 + 0.14 * grazing) * (1.0 - rough))
        if surface > 0 and normal[2] > 0.95:
            # One glossy bounce. Nearby objects block the probe, distant walls
            # contribute diffuse room light. No camera-space reflection mask.
            spread = rough * rough * 0.24
            coat = 0.029 + 0.85 * grazing
            if surface == 2:
                spread = rough * rough * 0.08
                coat = 0.065 + 0.78 * grazing
            direction = wp.normalize(mirror + spread * wp.sample_unit_sphere_surface(rng))
            length, tint, axis = query(scene, origin, direction, 6.0 / meters)
            transmission = wp.smoothstep(0.7, 2.5, length * meters)
            if tint[0] < 0.0:
                transmission = -tint[0]
                tint = wp.vec3(0.0)
            probe = sky * 0.315
            if surface == 2:
                polished = sky_color(env, rotation * mirror, 0)
                probe = wp.lerp(polished, sky, wp.clamp(rough * 1.5, 0.0, 1.0)) * 0.48
                # Diffuse light returned by the frame also carries the
                # directional illumination of the surrounding studio.
                # Suppress studio glare on side walls, where the reflected ray
                # does not face the aperture. Keep the actual glass transmission.
                facing = wp.smoothstep(0.45, 0.95, wp.abs(wp.dot(axis, direction)))
                if window[2] + window[3] > 0.0:
                    # Spread daylight onto the sill next to the actual USD pane.
                    q = point + direction * length
                    outside = wp.max(
                        wp.abs(q[0] - window[0]) - window[2], wp.abs(q[1] - window[1]) - window[3]
                    )
                    facing *= 1.0 - wp.smoothstep(0.06, 0.24, outside * meters)
                tint *= 0.25 + 1.8 * facing
                transmission = wp.max(
                    transmission, facing * 0.82 * wp.smoothstep(0.015, 0.10, length * meters)
                )
            radiance = wp.lerp(wp.cw_mul(tint, ambient), probe, transmission)
            spec += radiance * (ao * coat)
            diffuse *= 1.0 - coat
        else:
            spec += wp.min(sky, wp.vec3(2.5)) * (
                ao * (0.022 + 0.36 * grazing) * (1.0 - rough) * (0.3 + 0.7 * wp.max(0.0, normal[2]))
            )
        # Conductor reflectance is tinted by the base colour, applied by the
        # caller after shading. Keep dielectric highlights independent of it.
        reflected = wp.vec3(0.0)
        distance_m = float(0.0)
        if metal > 0.0:
            distance_m, other, _normal = query(scene, origin, mirror, 4.0 / meters)
            probe_m = wp.lerp(sky_color(env, rotation * mirror, 0), sky, rough * rough)
            reflected = wp.lerp(
                wp.cw_mul(wp.max(other, wp.vec3(0.0)), ambient),
                probe_m * 0.45,
                wp.smoothstep(0.1, 1.8, distance_m * meters),
            )
        for k in range(light_count):
            center = lights[k, 0]
            axis_u = lights[k, 1]
            axis_v = lights[k, 2]
            power = lights[k, 3]
            # Intersect the finite softbox with the mirror ray. Sampling the
            # narrow conductor lobe at a handful of point lights causes speckle.
            if metal > 0.0 and wp.length(axis_u) > 0.0 and wp.length(axis_v) > 0.0:
                plane = wp.normalize(wp.cross(axis_u, axis_v))
                denom = wp.dot(mirror, plane)
                if wp.abs(denom) > 0.0001:
                    t = wp.dot(center - origin, plane) / denom
                    if t > epsilon:
                        offset = origin + t * mirror - center
                        du = wp.abs(wp.dot(offset, wp.normalize(axis_u))) - wp.length(axis_u) * 0.5
                        dv = wp.abs(wp.dot(offset, wp.normalize(axis_v))) - wp.length(axis_v) * 0.5
                        width = wp.max(epsilon, t * rough * rough)
                        weight = 1.0 - wp.smoothstep(-width, width, wp.max(du, dv))
                        if weight > 0.0 and distance_m >= wp.min(t - epsilon, 4.0 / meters):
                            reflected += power * (weight * 10.0 / (1.0 + 20.0 * rough * rough))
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
                    block, _tint, _surface = query(
                        scene, origin, direction, wp.max(epsilon, distance - epsilon)
                    )
                    if block >= distance - epsilon:
                        falloff = 2.2 / wp.max(0.5, distance * distance * meters * meters)
                        energy = power * (falloff * ndotl / float(count))
                        diffuse += energy * (1.48 * (0.30 + 0.70 * ao))
                        half_dir = wp.normalize(direction - ray)
                        exponent = 2.0 / (rough * rough * rough)
                        lobe = wp.pow(wp.max(0.0, wp.dot(normal, half_dir)), exponent)
                        spec += energy * ((0.04 + 0.35 * grazing) * (exponent + 2.0) * 0.125 * lobe)
        # Dark metallic finishes absorb most of the normally incident light.
        # The residual rim is a dielectric interface at grazing angles.
        diffuse = wp.lerp(
            diffuse,
            reflected * (0.08 + 0.92 * wp.smoothstep(0.007, 0.02, wp.max(base[0], wp.max(base[1], base[2])))),
            metal,
        )
        spec *= 1.0 - metal
        spec += wp.min(sky, wp.vec3(2.0)) * (0.17 * metal * grazing * ao)
        return diffuse, spec

    return shade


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
