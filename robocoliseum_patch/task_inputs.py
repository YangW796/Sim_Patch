"""Resolve installed benchmark config and instance inputs without starting Kit."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path

import yaml


def isaac_entries(catalog):
    entries = [line.split()[0] for line in catalog.read_text().splitlines() if "[isaac;" in line]
    if not entries:
        raise ValueError("No Isaac entries. Use the plain text output of geniesim assets list.")
    return entries


def resolve(entry, instance):
    base = Path(os.environ["SIM_REPO_ROOT"]) / "source/geniesim_benchmark/src/geniesim_benchmark"
    cfg = base / "benchmark/config"
    files = {"entry": base / "config" / f"{entry}.yaml"}
    row = {"entry": entry, "instance": instance, "missing": []}

    if not files["entry"].is_file():
        registry = json.loads((cfg / "task_entry_names.json").read_text())
        for item in registry["entries"]:
            if entry in item.get("aliases", []):
                row["canonical_entry"] = item["name"]
                files["entry"] = base / "config" / f"{item['name']}.yaml"
                break

    def check():
        row["missing"] = [name for name, path in files.items() if not path.is_file()]
        return not row["missing"]

    if check():
        spec = yaml.safe_load(files["entry"].read_text())["benchmark"]
        task, subtask = spec["task_name"], spec["sub_task_name"]
        row.update(task=task, subtask=subtask, platform=spec["platform"])
        root = cfg / "llm_task" / subtask
        if instance is None:
            available = (
                sorted(int(p.name) for p in root.iterdir() if p.is_dir() and p.name.isdigit())
                if root.is_dir()
                else []
            )
            instance = 1 if 1 in available else next(iter(available), None)
        row["instance"] = instance
        directory = root / str(instance)
        files.update(
            config=cfg / "eval_tasks" / f"{task}.json",
            objects=directory / "scene.usda",
            instructions=directory / "instructions.json",
        )
        if files["config"].is_file():
            task_config = json.loads(files["config"].read_text())
            assets = Path(os.environ["SIM_ASSETS"])
            files["robot_config"] = base / "app/robot_cfg" / task_config["robot"]["robot_cfg"]
            scene = task_config["scene"].get("scene_usd")
            if isinstance(scene, str) and scene:
                files["background"] = assets / scene.lstrip("/")
            else:
                row["scene_source"] = "requires runtime resolution"
                for index, candidate in enumerate(scene or []):
                    files[f"background_candidate_{index}"] = assets / candidate.lstrip("/")
            if files["robot_config"].is_file():
                robot = json.loads(files["robot_config"].read_text())
                files["robot_asset"] = assets / robot["robot"]["robot_usd"].lstrip("/")
        check()
    row["files"] = {key: str(path) for key, path in files.items()}
    return row


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--catalog", type=Path)
    group.add_argument("--entry")
    p.add_argument("--instance", type=int, help="Default: 1 if available, otherwise first published instance")
    args = p.parse_args()
    if args.catalog:
        rows = [resolve(name, args.instance) for name in isaac_entries(args.catalog)]
        print(
            json.dumps(
                {"total": len(rows), "missing": Counter(k for r in rows for k in r["missing"]), "rows": rows},
                indent=2,
            )
        )
    else:
        print(json.dumps(resolve(args.entry, args.instance), indent=2))
