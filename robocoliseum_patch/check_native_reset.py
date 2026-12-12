"""Capture the same USD state at which the official PiEnv.reset requests its first observation."""

import json
import os
import runpy
import subprocess
import numpy as np
import coverage  # noqa: F401 - Pin the compatible venv provider before Kit preloads its vendored copy.
import sys
from pathlib import Path

out = Path(os.environ["ROBOCOLISEUM_RESET_OUTPUT"]).resolve()
base = Path(os.environ["SIM_REPO_ROOT"]) / "source/geniesim_benchmark/src/geniesim_benchmark"
sys.argv = [
    str(base / "app/app.py"),
    "--config",
    str(base / "config/g2op_if_pick_block_color.yaml"),
    "--app.headless",
    "true",
    "--benchmark.instance_ids",
    "1",
]
from geniesim_benchmark.app.workflow import app_launcher

factory = app_launcher.SimulationApp


def start(config, *args, **kwargs):
    config["extra_args"] = [
        *config.get("extra_args", []),
        "--/exts/omni.kit.renderer.core/autostartRenderer=false",
        "--/exts/omni.kit.renderer.core/present/enabled=false",
        "--/app/renderer/enabled=false",
        "--/app/vulkan=false",
        "--/app/window/enabled=false",
    ]
    return factory(config, *args, **kwargs)


app_launcher.SimulationApp = start
app = runpy.run_path(sys.argv[0], run_name="capture_official_app")
from geniesim_benchmark.benchmark.envs.pi_env import PiEnv
from geniesim_benchmark.benchmark.task_benchmark import TaskBenchmark
from pxr import UsdGeom
import omni.usd

native_obs = PiEnv.get_observation
native_reset = PiEnv.reset


def capture(self, *args, **kwargs):
    if sys._getframe(1).f_code is not native_reset.__code__:
        raise RuntimeError("Observation requested outside reset")

    def snapshot():
        stage = omni.usd.get_context().get_stage()
        prims = list(stage.Traverse())
        ids = [p for p in prims if p.GetName() == "benchmark_building_blocks_0542a922"]
        cameras = [p for p in prims if p.IsA(UsdGeom.Camera) and p.GetName() == "head_front_Camera"]
        if len(ids) != 1 or len(cameras) != 1:
            raise RuntimeError(
                f"Expected the instance-1 red block and one G2 head camera: {len(ids)}, {len(cameras)}"
            )
        evidence = dict(
            task="g2op_if_pick_block_color",
            instance=1,
            at="PiEnv.reset/first_observation",
            target=str(ids[0].GetPath()),
            camera=str(cameras[0].GetPath()),
            camera_world=list(map(list, UsdGeom.XformCache().GetLocalToWorldTransform(cameras[0]))),
            layers=[x.realPath for x in stage.GetUsedLayers() if x.realPath],
        )
        if not stage.Export(str(out / "reset.usdc")):
            raise RuntimeError("USD export failed")
        (out / "reset.json").write_text(json.dumps(evidence, indent=2))

    self.api_core.run_on_physics_loop(snapshot)
    obs = native_obs(self, fetch_images=False)
    evidence = json.loads((out / "reset.json").read_text())
    patch = Path(__file__).resolve().parent
    subprocess.run(
        [
            os.environ["WARP_PYTHON"],
            str(patch / "render_stage.py"),
            str(out / "reset.usdc"),
            evidence["camera"],
            str(out / "frame"),
            "--device",
            "cuda:0",
            "--size",
            "640",
            "400",
            "--target",
            evidence["target"],
        ],
        check=True,
    )
    from PIL import Image

    obs["images"][evidence["camera"]] = np.asarray(Image.open(out / "frame/rgb.png").convert("RGB"))
    return obs


def checked_reset(self):
    obs = native_reset(self)
    frame = json.loads((out / "reset.json").read_text())
    rgb = obs["images"][frame["camera"]]
    (out / "returned.json").write_text(
        json.dumps(
            {"size": list(rgb.shape), "state_groups": list(obs["states"]), "using": "Warp head camera"},
            indent=2,
        )
    )
    os._exit(0)


PiEnv.reset = checked_reset

PiEnv.get_observation = capture


# The probe ends at observation 0; no connection to a policy server is needed.
class NoInference:
    def set_episode_idx(self, idx):
        self.episode_idx = idx

    def reset(self):
        pass


TaskBenchmark.create_policy = lambda self: setattr(self, "policy", NoInference())
# Preserve the native task manager and physics callbacks. Warp owns the first camera observation.
import traceback

globals_ = app["main"].__globals__
original_step = globals_["step_world"]


def physics_step(world, render, timeline):
    try:
        if not world.is_playing():
            omni.kit.app.get_app().update()
        else:
            original_step(world, False, timeline)
    except BaseException:
        traceback.print_exc()
        raise


globals_["step_world"] = physics_step
original_running = globals_["simulation_app"].is_running


def check_running():
    value = original_running()
    if not value:
        print("Kit reported is_running=False before first observation", flush=True)
    return value


globals_["simulation_app"].is_running = check_running
from geniesim_benchmark.app.task_manager import TaskManager

worker_error = TaskManager._record_worker_failure


def record(self, error):
    traceback.print_exception(error)
    return worker_error(self, error)


TaskManager._record_worker_failure = record
app["main"]()
