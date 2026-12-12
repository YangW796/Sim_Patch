"""Advance a composed rigid task stage using the SDK's PhysX API without SimulationApp."""

import argparse
import json
import os
from pathlib import Path
import sys

parser = argparse.ArgumentParser()
parser.add_argument("stage_file", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument(
    "--settle", action="store_true", help="Require three stable 20-tick windows before exporting"
)
opts = parser.parse_args()
stage_file, output = opts.stage_file, opts.output
sdk = Path(os.environ["ISAAC_SIM_ROOT"]).resolve()
os.environ["CARB_APP_PATH"] = str(sdk / "kit")
sys.path.insert(0, str(sdk / "kit"))
from kit_app import KitApp

app = KitApp()
args = [str(Path(__file__).with_name("physx.kit")), "--no-window"]
for folder in ("extscache", "exts", "kit/exts", "kit/extscore"):
    args.extend(["--ext-folder", str(sdk / folder)])
if os.geteuid() == 0:
    args.append("--allow-root")
app.startup(args)
try:
    from omni.physx import get_physx_interface, get_physx_simulation_interface
    from pxr import Usd, UsdGeom, UsdPhysics, UsdUtils

    manager = app.extension_manager

    # Inspect before opening the scene and again after writeback.
    def check_renderer():
        active = [
            n
            for n in ("omni.kit.renderer.init", "omni.hydra.rtx", "omni.replicator.core")
            if manager.is_extension_enabled(n)
        ]
        if active:
            raise RuntimeError(f"Unexpected rendering extensions: {active}")

    check_renderer()
    stage = Usd.Stage.Open(str(stage_file.resolve()))
    cache = UsdUtils.StageCache.Get()
    identifier = cache.Insert(stage).ToLongInt()
    blocks = [
        p
        for p in stage.Traverse()
        if str(p.GetPath()).startswith("/Workspace/")
        and p.HasAPI(UsdPhysics.RigidBodyAPI)
        and not UsdPhysics.RigidBodyAPI(p).GetKinematicEnabledAttr().Get()
    ]

    if not any(p.IsA(UsdPhysics.Scene) for p in stage.Traverse()):
        UsdPhysics.Scene.Define(stage, "/World/PhysicsScene")

    def positions():
        xf = UsdGeom.XformCache()
        return [xf.GetLocalToWorldTransform(p).ExtractTranslation() for p in blocks]

    original = positions()
    sim = get_physx_simulation_interface()
    if not sim.attach_stage(identifier):
        raise RuntimeError("PhysX did not attach the task stage")
    try:
        stable = 0
        previous = original
        for step in range(480 if opts.settle else 20):
            sim.simulate(1 / 120, step / 120)
            sim.fetch_results()
            if opts.settle and (step + 1) % 20 == 0:
                get_physx_interface().update_transformations(False, True)
                current = positions()
                travel = max(
                    ((a - b).GetLength() for a, b in zip(previous, current)), default=0.0
                ) * UsdGeom.GetStageMetersPerUnit(stage)
                stable = stable + 1 if travel < 0.0005 else 0
                previous = current
                if stable >= 3:
                    break
        if opts.settle and stable < 3:
            raise RuntimeError("Task blocks did not settle within four simulated seconds")
        get_physx_interface().update_transformations(False, True)
        check_renderer()
        distance = max(((a - b).GetLength() for a, b in zip(original, positions())), default=0.0)
        if not 0 <= distance < float("inf"):
            raise RuntimeError("No finite dynamic block displacement after stepping")
        if not stage.Export(str(output.resolve())):
            raise RuntimeError("Physics snapshot export failed")
        print(
            json.dumps(
                dict(
                    steps=step + 1,
                    stable_windows=stable,
                    block_positions={str(p.GetPath()): list(pos) for p, pos in zip(blocks, positions())},
                    rigid_blocks=len(blocks),
                    max_displacement_stage_units=distance,
                    graphics_mappings=sorted(
                        {
                            l.split()[-1]
                            for l in Path("/proc/self/maps").read_text().splitlines()
                            if any(k in l.lower() for k in ("libvulkan", "libegl.so", "libglx.so"))
                        }
                    ),
                )
            ),
            flush=True,
        )
    finally:
        sim.detach_stage()
        cache.Erase(stage)
finally:
    app.shutdown()
