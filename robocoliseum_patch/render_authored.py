"""Render the initialized robot in the original layout; optionally refresh stepped frames too."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from pose_scene import pose_scene

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("catalog", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--device", default="cpu")
parser.add_argument("--workers", type=int, default=2)
parser.add_argument("--refresh-catalog", action="store_true")
parser.add_argument("--entry", action="append")
args = parser.parse_args()
entries = json.loads((args.catalog / "catalog-results.json").read_text())


def frame(stage, source, output):
    with TemporaryDirectory(dir=output) as tmp:
        command = [
            sys.executable,
            Path(__file__).with_name("render_stage.py"),
            stage,
            source["camera"],
            tmp,
            "--device",
            args.device,
            "--size",
            *map(str, source["size"]),
        ]
        if source.get("target"):
            command.extend(["--target", source["target"]])
        with (output / "camera-render.log").open("w") as log:
            subprocess.run(command, stdout=log, stderr=log, check=True, timeout=900)
        result = json.loads((Path(tmp) / "frame.json").read_text())
        if not result["depth_finite"] or not result["hit_pixels"] or result["rgb_std"] < 1:
            raise ValueError(f"Invalid camera buffers for {stage}")
        for path in sorted(Path(tmp).iterdir(), key=lambda p: p.name == "frame.json"):
            path.replace(output / path.name)


def render(entry):
    name = entry["entry"]
    if args.entry and name not in args.entry:
        return
    folder = args.catalog / name
    source = json.loads((folder / "source.json").read_text())
    output = args.output / name
    output.mkdir(parents=True, exist_ok=True)
    stage = output / "posed.usda"
    calibration = pose_scene(folder / "composed.usda", folder / "stepped.usdc", stage, source["camera"])
    frame(stage, source, output)
    (output / "camera-pose.json").write_text(json.dumps(calibration, indent=2))
    if args.refresh_catalog:
        frame(folder / "stepped.usdc", source, folder)
    print(name, "OK", flush=True)


with ThreadPoolExecutor(args.workers) as pool:
    list(pool.map(render, entries))
