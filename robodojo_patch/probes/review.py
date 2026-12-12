"""Produce an inspectable gallery and a machine-readable RGB-D verification manifest."""

import argparse
import json
import re
from collections import Counter
from html import escape
from pathlib import Path
from statistics import median

import numpy as np
from PIL import Image

from dojo_runtime.catalog import dojo_root, layout_files, layout_identity

from .particles import physics_errors

CAMERAS = ("front", "wrist_left", "wrist_right", "after")


def inspect(root, task, kind):
    result = root / task / "result.json"
    row = {"task": task, "kind": kind, "status": "pending"}
    if not result.exists():
        return row
    row.update(json.loads(result.read_text()))
    if row["status"] != "passed":
        return row
    path = root / row["path"]
    mats = json.loads((path / "materials.json").read_text())
    textures = {i["texture"] for i in mats["bindings"] if i["texture"]}
    tables = {i["texture"] for i in mats["bindings"] if "/Table/" in i["mesh"] and i["texture"]}
    seed = row.get("eval_seed", 0)
    layout = layout_files(dojo_root(), seed)[task][row["layout"]]
    identity = layout_identity(layout)
    row["layout_provenance"] = "inferred" if "layout_sha256" not in row else "recorded"
    if any(row.get(k, v) != v for k, v in identity.items()):
        row.update(status="review", layout_provenance="mismatch")
    row["review_layout"] = {"eval_seed": seed, **identity}
    expected = json.loads(layout.read_text())
    row["expects_table"] = bool(expected.get("Table"))
    row["belt_textures"] = len(
        {i["texture"] for i in mats["bindings"] if "/dynamic/conveyor/" in i["mesh"].lower() and i["texture"]}
    )
    row.update(textures=len(textures), table=sorted(tables), projected_uv=mats["projected_uv"])
    depth = {name: np.load(path / f"{name}.npy") for name in CAMERAS}
    row["lighting"] = mats.get("lighting")
    row["rgb"] = {}
    for name in CAMERAS:
        with Image.open(path / f"{name}.png") as image:
            luminance = np.asarray(image.convert("L"))
            row["rgb"][name] = dict(
                size=image.size,
                mean=float(luminance.mean()),
                std=float(luminance.std()),
                dark=float((luminance <= 5).mean()),
                white=float((luminance >= 250).mean()),
            )
    row["min_depth_coverage"] = min(float(np.mean(np.isfinite(d) & (d > 0))) for d in depth.values())
    row["depth_change_fraction"] = float(np.mean(np.abs(depth["wrist_right"] - depth["after"]) > 0.001))
    row["pose_error_mm"] = abs(row["tcp_delta"] - row["wrist_delta"]) * 1000
    row["native_size"] = all(d.shape == (480, 640) for d in depth.values())
    log = (path / "run.log").read_text(errors="replace")
    if row.get("renderer", "").startswith("newton_warp"):
        row["cuda_views"] = sum(map(int, re.findall(r"^Newton cuda:0 cold (?:True|False) views (\d+) batches ", log, re.M)))
    else:
        row["cuda_views"] = sum(" cuda:0 " in line and line.endswith(" triangles") for line in log.splitlines())
    motion = []
    if row.get("particles"):
        row["physics_errors"] = physics_errors(path / "run.log")
        if row["physics_errors"]:
            row["status"] = "review"
        motion = json.loads((path / "motion.json").read_text())
        for state in motion:
            stem = path / f"motion-{state['step']}"
            with Image.open(stem.with_suffix(".png")) as image:
                if image.size != (640, 480) or np.asarray(image).std() < 2:
                    row["status"] = "review"
            z = np.load(stem.with_suffix(".npy"))
            if z.shape != (480, 640) or not np.isfinite(z).all() or (z > 0).mean() < 0.01:
                row["status"] = "review"
        if len(motion) < 4:
            row["status"] = "review"
        row["motion"] = motion
    if (
        row["cuda_views"] < 4 + len(motion)
        or not row["native_size"]
        or any(v["size"] != (640, 480) or v["std"] < 2 for v in row["rgb"].values())
        or row["min_depth_coverage"] < 0.01
        or row["depth_change_fraction"] < 0.01
    ):
        row["status"] = "review"
    return row


def card(r):
    title = escape(r["task"])
    if r["status"] not in ("passed", "review"):
        return f"<article><h2>{title}</h2><pre>{escape(r.get('error', r['status']))}</pre></article>"
    path = escape(r["path"])
    if r.get("physics_errors"):
        title += " · 暂不支持 · PhysX 粒子碰撞异常"
    table = escape(", ".join(Path(t).name for t in r["table"]) or "需核查桌面")
    if not r["expects_table"] and r["belt_textures"]:
        table = f"传送带 · {r['belt_textures']} 张贴图"
    label = (
        f"{escape(r['status'])} · seed {r['review_layout']['eval_seed']} · {r['layout_provenance']} "
        f"· 布局 {r['layout']} · {r['textures']} 张贴图 · {table}"
    )
    metrics = (
        f"三视角 {r['views_seconds']:.2f} s · 复采 {r['wrist_seconds']:.2f} s · "
        f"腕部深度变化 {r['depth_change_fraction']:.1%}"
    )
    images = "".join(
        f'<a href="{path}/{name}.png"><img loading="lazy" src="{path}/{name}.png" alt="{name}"></a>'
        for name in CAMERAS
    )
    extra = ""
    if r.get("particles"):
        info = r["particles"]
        detail = f"{info['count']} 个目标粒子 · 非刚性残差 P95 峰值 {info['peak_p95_mm']:.1f} mm"
        if info["kind"] == "fluid":
            detail += f" · 随瓶抬升 {info['lift_fraction']:.1%} · 中位高度下降 {info['drop_mm']:.1f} mm"
        frames = ""
        for state in r["motion"]:
            url = f"{path}/motion-{state['step']}.png"
            frames += f'<a href="{url}"><img loading="lazy" src="{url}">{state["seconds"]:.3f} s</a>'
        extra = f'<p>{detail} · <a href="{path}/motion.json">物理读数</a></p><div>{frames}</div>'
    return (
        f"<article><h2>{title}</h2><p>{label}</p><div>{images}</div><p>{metrics} · "
        f'<a href="{path}/materials.json">材质</a></p>{extra}</article>'
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    root = p.parse_args().directory.resolve()
    tasks = json.loads((root / "tasks.json").read_text())
    rows = [inspect(root, k, v) for k, v in sorted(tasks.items())]
    ok = [r for r in rows if r["status"] == "passed"]
    metrics = dict(
        status=Counter(r["status"] for r in rows),
        passed_by_kind=Counter(r["kind"] for r in ok),
        table_check=[r["task"] for r in ok if r["expects_table"] and not r["table"]],
        clipping_check=[
            r["task"] for r in ok if any(v["dark"] > 0.4 or v["white"] > 0.4 for v in r["rgb"].values())
        ],
        projected=[r["task"] for r in ok if r["projected_uv"]],
        median_seconds={k: median(r[k] for r in ok) for k in ("views_seconds", "wrist_seconds")}
        if ok
        else {},
    )
    print(json.dumps(metrics))
    (root / "review.json").write_text(json.dumps(dict(metrics=metrics, rows=rows), indent=2))
    doc = """<!doctype html><html lang="zh"><meta charset="utf-8"><title>RoboDojo · Warp RGB-D</title>
<style>body{margin:3%;background:#eef2f4;font:16px system-ui;color:#17313b}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(490px,100%),1fr));gap:18px}
article{background:white;padding:18px;border-radius:12px}
div{display:grid;grid-template-columns:1fr 1fr;gap:4px}img{width:100%;display:block}
pre{white-space:pre-wrap}p{overflow-wrap:anywhere}a{color:#006467}h2{margin:0;font-size:19px}</style>"""
    doc += (
        f"<h1>RoboDojo · H200 Warp　{len(ok)}/{len(rows)} 通过</h1>"
        "<p>按前视、左腕、右腕、移动后右腕排列。点击查看原图。"
        "深度变化为移动前后差值超过 1 mm 的像素占比。验收不计任务成功率。</p>"
    )
    if any(r.get("particles") for r in ok):
        doc += "<p>下方四张为受控扰动后的主相机序列。布料施加一次局部初速度，液体只驱动瓶子。时间从扰动开始计。</p>"
    (root / "index.html").write_text(doc + "<main>" + "".join(map(card, rows)) + "</main></html>")


if __name__ == "__main__":
    main()
