"""Attempt one composed instance per indexed Isaac task and record per-stage results."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import signal
import os
import sys
import re

from task_inputs import isaac_entries, resolve


def run(entry):
    folder = args.out / entry
    folder.mkdir(exist_ok=True)
    status_file = folder / "catalog-status.json"
    if (
        status_file.exists()
        and all(
            (folder / name).is_file()
            for name in ("composed.usda", "stepped.usdc", "rgb.png", "frame.json", "depth_m.npy")
        )
        and json.loads(status_file.read_text()).get("stage") == "rendered"
    ):
        return
    result = {"entry": entry, "native_reset": "unverified", "stage": "resolve"}
    try:
        row = resolve(entry, args.instance)
        (folder / "inputs.json").write_text(json.dumps(row, indent=2))
        if row["missing"]:
            raise FileNotFoundError(row["missing"])
        usd = folder / "composed.usda"
        usd.unlink(missing_ok=True)
        snap = folder / "stepped.usdc"

        def call(label, commands):
            result["stage"] = label
            with (folder / (label + ".log")).open("w") as log:
                with subprocess.Popen(
                    commands, stdout=log, stderr=subprocess.STDOUT, start_new_session=True
                ) as proc:
                    try:
                        code = proc.wait(timeout=900)
                    except BaseException:
                        # The SDK launcher is a shell with child processes.
                        try:
                            os.killpg(proc.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        raise
                    if code:
                        raise subprocess.CalledProcessError(code, commands)

        call("compose", [python, scripts / "pick_scene.py", usd, folder / "inputs.json"])
        src = json.loads((folder / "source.json").read_text())
        call("physics", ["bash", sdk / "python.sh", scripts / "step_stage.py", usd, snap])
        call(
            "render",
            [
                python,
                scripts / "render_stage.py",
                snap,
                src["camera"],
                folder,
                "--device",
                args.device,
                "--size",
                *map(str, src["size"]),
                *(["--target", src["target"]] if src["target"] else []),
            ],
        )
        frame = json.loads((folder / "frame.json").read_text())
        if not frame["hit_pixels"] or not frame["depth_finite"] or frame["rgb_std"] < 1.0:
            raise RuntimeError("empty, nonfinite or near-uniform frame")
        result.update(
            stage="rendered", hit_pixels=frame["hit_pixels"], target_pixels=frame.get("target_pixels")
        )
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as e:
        result["error"] = str(e)
    status_file.write_text(json.dumps(result, indent=2))
    print(entry, result["stage"], result.get("error", ""), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--workers", type=int, default=2)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--entry", action="append", help="One or more Isaac task IDs")
    source.add_argument("--catalog", type=Path, help="Plain text output of geniesim assets list")
    p.add_argument("--instance", type=int)
    args = p.parse_args()
    args.out = args.out.resolve()
    args.out.mkdir(exist_ok=True, parents=True)
    scripts = Path(__file__).resolve().parent
    sdk = Path(os.environ["ISAAC_SIM_ROOT"]).resolve()
    python = sys.executable
    names = args.entry or isaac_entries(args.catalog)
    if not names or any(not re.fullmatch(r"[a-zA-Z0-9_-]+", n) for n in names):
        p.error("Expected Isaac task IDs or plain benchmark list output")
    if len(set(names)) != len(names):
        p.error("Duplicate task IDs")
    manifest = args.out / "selection.json"
    spec = dict(entries=names, instance=args.instance, device=args.device)
    if manifest.exists() and json.loads(manifest.read_text()) != spec:
        p.error("Use a fresh directory for a different selection")
    manifest.write_text(json.dumps(spec, indent=2))
    with ThreadPoolExecutor(args.workers) as pool:
        list(pool.map(run, names))
    statuses = [json.loads((args.out / n / "catalog-status.json").read_text()) for n in names]
    (args.out / "catalog-results.json").write_text(json.dumps(statuses, indent=2))
    raise SystemExit(any(row["stage"] != "rendered" for row in statuses))
