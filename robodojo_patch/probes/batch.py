"""Validate each task in a fresh Kit process, with resumable per-task records."""

import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from dojo_runtime.catalog import dojo_root, layouts

PATCH_ROOT = Path(__file__).resolve().parents[1]


def write(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=2))
    tmp.replace(path)


def run(out, task):
    directory = out / task
    directory.mkdir(exist_ok=True)
    record = directory / "result.json"
    if record.exists():
        return json.loads(record.read_text())
    attempt = directory / str(time.time_ns())
    start = time.monotonic()
    rc = subprocess.run(["bash", str(PATCH_ROOT / "run.sh"), str(attempt), task]).returncode
    report = attempt / "report.json"
    passed = rc == 0 and report.is_file()
    row = dict(
        task=task,
        status="passed" if passed else "failed",
        rc=rc,
        seconds=round(time.monotonic() - start, 2),
        path=str(attempt.relative_to(out)),
    )
    if passed:
        row.update(json.loads(report.read_text()))
        if row.get("particles"):
            from .particles import physics_errors

            errors = physics_errors(attempt / "run.log")
            if errors:
                row.update(status="failed", error="\n".join(errors))
    else:
        for name in ("error.log", "run.log"):
            path = attempt / name
            if path.is_file():
                lines = path.read_text(errors="replace").splitlines()
                row["error"] = "\n".join(lines[-4:])[-800:]
                break
    write(record, row)
    return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--parallel", type=int, default=4)
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--particles", action="store_true", help="Plan native garment and liquid tasks only")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    manifest = out / "tasks.json"
    if args.plan:
        root = dojo_root()
        plan = {name: group for name, group, _ in layouts(root, particles=args.particles)}
        if plan.pop("pour_liquid_into_cup_random", None):
            print(
                "Skipped pour_liquid_into_cup_random: incompatible PhysX GPU particle contacts",
                file=sys.stderr,
            )
        write(manifest, plan)
        sys.exit(0)
    tasks = json.loads(manifest.read_text())
    results = []
    with ThreadPoolExecutor(args.parallel) as pool:
        for future in as_completed([pool.submit(run, out, t) for t in tasks]):
            row = future.result()
            results.append(row)
            print(len(results), row, flush=True)
            write(
                out / "summary.json",
                dict(total=len(tasks), passed=sum(r["status"] == "passed" for r in results), results=results),
            )
    sys.exit(int(any(r["status"] != "passed" for r in results)))
