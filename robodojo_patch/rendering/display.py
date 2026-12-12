"""A single display response for all cameras. No frame-dependent auto exposure."""

import numpy as np

# Map luminance, not channels, so a dark red surface does not turn saturated orange.
_LEVELS = np.array([0, 28, 40, 50, 68, 95, 155, 215, 255])
_OUTPUT = np.array([0, 9, 20, 40, 85, 119, 178, 226, 255])


def display_rgb(rgb):
    y = (rgb.astype(np.uint16) @ np.array([77, 150, 29], dtype=np.uint16) + 128) >> 8
    gain = np.interp(np.arange(256), _LEVELS, _OUTPUT) / np.maximum(1, np.arange(256))
    return np.clip(rgb * gain.astype(np.float32)[y, None] + 0.5, 0, 255).astype(np.uint8)


def tone_map(image):
    """Roll off linear highlights in place before transparency and resampling."""
    np.maximum(image, 0, out=image)
    image /= 1.0 + 0.58 * image
    np.power(image, 1 / 2.2, out=image)
    return image
