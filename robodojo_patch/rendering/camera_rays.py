from functools import lru_cache

import numpy as np


@lru_cache(maxsize=4)
def pinhole(width, height, fx, fy, cx, cy, samples):
    """Native integer pixel centers, including the center ray at odd sample counts."""
    x = (np.arange(width * samples) - ((cx + 0.5) * samples - 0.5)) / (fx * samples)
    y = (np.arange(height * samples) - ((cy + 0.5) * samples - 0.5)) / (fy * samples)
    slopes = np.empty((len(y), len(x), 2), dtype=np.float32)
    slopes[..., 0], slopes[..., 1] = x[None, :], -y[:, None]
    return slopes
