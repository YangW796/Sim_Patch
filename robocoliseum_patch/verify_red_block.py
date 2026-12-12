"""Verify the visible target for official instruction 1 of pick_block_color instance 1."""

import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw

frame = Path(sys.argv[1])
rgb = np.asarray(Image.open(frame / "rgb.png").convert("RGB"), dtype=np.float32)
mask = np.asarray(Image.open(frame / "target-mask.png")).astype(bool)
depth = np.load(frame / "depth_m.npy")
meta = json.loads((frame / "frame.json").read_text())
if meta.get("target", "").split("/")[-1] != "benchmark_building_blocks_0542a922":
    raise ValueError("Unexpected target for red-block instruction")
if meta["size"] != [640, 400] or mask.shape != depth.shape or rgb.shape[:2] != mask.shape:
    raise ValueError("Camera buffers differ in size")
yy, xx = np.nonzero(mask)
result = dict(pixels=len(xx), target=meta["target"], camera=meta["camera"], size=meta["size"])
if len(xx):
    r, g, b = rgb[mask].T
    result.update(
        bbox=[int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())],
        red_fraction=float(np.mean((r > 1.3 * g) & (r > 1.3 * b) & (r > 40))),
        median_rgb=np.median(rgb[mask], axis=0).tolist(),
        median_depth_m=float(np.median(depth[mask])),
    )
    im = Image.open(frame / "rgb.png").convert("RGB")
    ImageDraw.Draw(im).rectangle(tuple(result["bbox"]), outline="white", width=1)
    im.save(frame / "target-review.png")
result["passed"] = bool(len(xx) >= 16 and result["red_fraction"] > 0.5 and np.all(depth[mask] > 0))
(frame / "visibility.json").write_text(json.dumps(result, indent=2))
print(result)
if not result["passed"]:
    raise SystemExit(1)
