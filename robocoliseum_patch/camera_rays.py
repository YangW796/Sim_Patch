import numpy as np


def camera_rays(camera, time, width, height, metadata=None, sample_axis=1):
    """Camera-local ray slopes. OpenCV pixels use integer centers, USD windows use pixel edges."""
    prim = camera.GetPrim()
    prefix = "omni:lensdistortion:opencvPinhole:"

    def attr(name):
        value = prim.GetAttribute(prefix + name)
        return value.Get(time) if value else None

    rows, cols = np.indices((height, width), dtype=np.float64)
    size = attr("imageSize")
    if size is not None:
        sw, sh = size
        fx, fy, cx, cy = [attr(k) for k in ("fx", "fy", "cx", "cy")]
        if min(sw, sh, fx, fy) <= 0:
            raise ValueError(f"invalid OpenCV calibration on {prim.GetPath()}")
        scale_x, scale_y = width / sw, height / sh
        focal_x, focal_y = fx * scale_x, fy * scale_y
        square_pixels = str(prim.GetPath()) == "/robot/base_link/head_camera"
        if square_pixels:
            # AgileX and ARXOne inspection frames retain horizontal coverage.
            focal_y = focal_x
        center_x, center_y = (cx + 0.5) * scale_x - 0.5, (cy + 0.5) * scale_y - 0.5
        if metadata is not None:
            metadata["camera_intrinsics"] = dict(
                mode="square_pixels_keep_horizontal_fov" if square_pixels else "authored",
                authored=dict(size=[sw, sh], fx=fx, fy=fy, cx=cx, cy=cy),
                fx=focal_x / sample_axis,
                fy=focal_y / sample_axis,
                cx=(center_x + 0.5) / sample_axis - 0.5,
                cy=(center_y + 0.5) / sample_axis - 0.5,
                distortion={k: float(attr(k) or 0) for k in ("k1", "k2", "k3", "k4", "k5", "k6", "p1", "p2")},
            )
        xd = (cols - center_x) / focal_x
        yd = (rows - center_y) / focal_y
        k1, k2, k3, k4, k5, k6, p1, p2 = [
            float(attr(k) or 0) for k in ("k1", "k2", "k3", "k4", "k5", "k6", "p1", "p2")
        ]
        if not any((k1, k2, k3, k4, k5, k6, p1, p2)):
            return np.stack((xd, -yd), axis=-1)
        x, y = xd, yd
        for _ in range(12):
            r2 = x * x + y * y
            inv = (1 + r2 * (k4 + r2 * (k5 + r2 * k6))) / (1 + r2 * (k1 + r2 * (k2 + r2 * k3)))
            dx = 2 * p1 * x * y + p2 * (r2 + 2 * x * x)
            dy = p1 * (r2 + 2 * y * y) + 2 * p2 * x * y
            x, y = (xd - dx) * inv, (yd - dy) * inv
        return np.stack((x, -y), axis=-1)
    projection = prim.GetAttribute("cameraProjectionType")
    if projection and projection.Get(time) not in (None, "pinhole"):
        raise ValueError(f"unsupported lens on {prim.GetPath()}")
    frustum = camera.GetCamera(time).frustum
    window = frustum.GetWindow()
    left, bottom = window.GetMin()
    right, top = window.GetMax()
    x = left + (cols + 0.5) * (right - left) / width
    y = top - (rows + 0.5) * (top - bottom) / height
    return np.stack((x, y), axis=-1) / frustum.GetReferencePlaneDepth()
