"""Read the lowest numbered official ARX X5 evaluation layout for each task."""

import hashlib
import json
import os
from pathlib import Path


def dojo_root():
    return Path(os.environ["ROBODOJO_ROOT"]).resolve()


RIGID = {"Geometry", "Rigid", "Dynamic", "Articulation", "Clutter"}


def layout_files(root, seed=0):
    """SeedManager indexes numerically sorted filenames, including sparse suffixes."""
    directory = root / "Assets/Eval_Layout/RoboDojo/arx_x5" / str(seed)
    groups = {}
    for path in directory.glob("*.json"):
        name, _, suffix = path.stem.rpartition("_")
        if name and suffix.isdecimal():
            groups.setdefault(name, []).append(path)
    if not groups:
        raise FileNotFoundError(directory)
    for files in groups.values():
        files.sort(key=lambda p: int(p.stem.rsplit("_", 1)[1]))
    return groups


def layout_identity(path):
    return {"layout_file": path.name, "layout_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def layouts(root, *, particles=False):
    for name, files in sorted(layout_files(root).items()):
        path = files[0]
        data = json.loads(path.read_text())
        if particles:
            if data.get("Garment") or data.get("Fluid"):
                yield name, "cloth" if data.get("Garment") else "fluid", data
            continue
        if data.get("Garment") or data.get("Fluid") or not any(data.get(k) for k in RIGID):
            continue
        group = "articulated" if data.get("Articulation") else "conveyor" if data.get("Dynamic") else "rigid"
        yield name, group, data


def assets(root, data):
    for kind in sorted(RIGID):
        for key, rows in (data.get(kind) or {}).items():
            for row in rows:
                group = "Clutter" if row.get("type") == "cluttered" else kind
                base = (
                    root
                    / "Assets/Object/RoboDojo"
                    / group
                    / row.get("category", key)
                    / f"{row['category_idx']:05d}"
                )
                for ext in ("usdz", "usd", "usdc", "usda"):
                    path = base / f"object.{ext}"
                    if path.is_file():
                        yield path
                        break
                else:
                    raise FileNotFoundError(base)
