"""Compare both workers on one check.py reset snapshot without running physics again."""
import argparse
import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image


def compare(source, output, device):
    views = json.loads((source / "views.json").read_text())
    output.mkdir(parents=True, exist_ok=False)
    rows, stats = [], {}
    with TemporaryDirectory() as tmp:
        folders = []
        for backend, variable in (("custom_warp", "DOJO_WARP_PYTHON"), ("newton_warp", "DOJO_NEWTON_PYTHON")):
            folder = Path(tmp) / backend
            folder.mkdir()
            folders.append(folder)
            (folder / "scene.usdc").symlink_to((source / "reset.usdc").resolve(strict=True))
            (folder / "views.json").write_text(json.dumps(list(views.values())))
            subprocess.run([os.environ[variable], "-I", str(Path(__file__).resolve().parents[1] / "render.py"),
                            "--directory", str(folder), "--backend", backend, "--device", device], check=True)
        for i, name in enumerate(views):
            with np.load(folders[0] / f"{i}.npz") as a, np.load(folders[1] / f"{i}.npz") as b:
                rows.append(np.hstack([a["rgb"], b["rgb"]]))
                x, y = a["depth"], b["depth"]
                vx, vy = np.isfinite(x) & (x > 0), np.isfinite(y) & (y > 0)
                valid = vx & vy
                if not valid.any():
                    raise ValueError(f"No shared depth for {name}")
                mm = np.abs(x[valid] - y[valid]) * 1000
                stats[name] = dict(coverage=float(valid.mean()), mask_mismatch=int((vx != vy).sum()),
                                   p99_mm=float(np.percentile(mm, 99)), over_1mm=int((mm > 1).sum()))
    Image.fromarray(np.vstack(rows)).save(output / "custom-left-newton-right.png")
    (output / "depth.json").write_text(json.dumps(stats, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--device", choices=["cuda:0", "cpu"], default="cuda:0")
    args = parser.parse_args()
    compare(args.source, args.output, args.device)
