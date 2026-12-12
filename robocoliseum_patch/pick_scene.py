"""Compose an indexed benchmark instance with its authored robot and camera."""

import json
import math
import os
from pathlib import Path
import re
import sys
import numpy as np
from pxr import Gf, Usd, UsdGeom, UsdPhysics
from geniesim_benchmark.benchmark.config.robot_init_states import TASK_INFO_DICT
from geniesim_benchmark.utils.name_utils import ROBOT_CONFIGS, robot_type_mapping

out = Path(sys.argv[1]).resolve()
assets = Path(os.environ["SIM_ASSETS"])
base = Path(os.environ["SIM_REPO_ROOT"]) / "source/geniesim_benchmark/src/geniesim_benchmark"
cfgdir = base / "benchmark/config"
if len(sys.argv) > 2:
    entry = json.loads(Path(sys.argv[2]).read_text())
    if entry["missing"]:
        raise FileNotFoundError(entry["missing"])
    files = {key: Path(value) for key, value in entry["files"].items()}
    task = json.loads(files["config"].read_text())
    inst = files["objects"].parent
    subtask = entry["subtask"]
else:
    task = json.loads((cfgdir / "eval_tasks/table_task_1_g2_op.json").read_text())
    inst = cfgdir / "llm_task/pick_block_color/1"
    subtask = "pick_block_color"
instruction = json.loads((inst / "instructions.json").read_text())["instructions"][0]
robot_cfg = json.loads((base / "app/robot_cfg" / task["robot"]["robot_cfg"]).read_text())
robot_asset = robot_cfg["robot"]["robot_usd"]
camera = task["recording_setting"]["camera_list"][0]
robot_root = "/" + camera.split("/")[1]
scene = task["scene"]["scene_usd"]
if isinstance(scene, list):
    scene = str(np.random.RandomState(int(inst.name)).choice(scene))


def localize(match):
    p = assets / match[1]
    if not p.is_file():
        raise FileNotFoundError(p)
    return f"@{p}@"


objects = out.parent / f"instance-{inst.name}.usda"
objects.write_text(re.sub(r"@/geniesim_assets/([^@]+)@", localize, (inst / "scene.usda").read_text()))
stage = Usd.Stage.CreateNew(str(out))
UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
UsdGeom.SetStageMetersPerUnit(stage, 1.0)
for prim, path in [
    ("/World", assets / scene.lstrip("/")),
    ("/Workspace", objects),
    (robot_root, assets / robot_asset.lstrip("/")),
]:
    if not path.exists():
        raise FileNotFoundError(path)
    stage.DefinePrim(prim, "Xform").GetReferences().AddReference(
        "./" + path.name if path == objects else str(path)
    )
robot = stage.GetPrimAtPath(robot_root)
xf = UsdGeom.Xformable(robot)
xf.ClearXformOpOrder()
poses = task["robot"]["robot_init_pose"]
workspace = task["scene"]["scene_id"].split("/")[-1]
pose = poses.get(workspace, poses)
xf.AddTranslateOp(opSuffix="reset").Set(Gf.Vec3d(*pose["position"]))
w, x, y, z = pose["quaternion"]
xf.AddOrientOp(UsdGeom.XformOp.PrecisionDouble, "reset").Set(Gf.Quatd(w, Gf.Vec3d(x, y, z)))
robot_type = robot_type_mapping(task["robot"]["robot_cfg"])
state = TASK_INFO_DICT[subtask][robot_type]
cfg = ROBOT_CONFIGS[robot_type]
body = state.get("body_state", [])
head = state.get("head_state", [])
if robot_type.startswith("G1"):
    head, body = body[:2], body[2:4]
hand = state["init_hand"]
fingers = cfg["gripper_joints"]
if len(fingers) <= 2 or len(hand) != len(fingers):
    hand = cfg["init_gripper_open"]
targets = {}
for key, values in [
    ("waist_joints", body),
    ("arm_joints", state["init_arm"]),
    ("head_joints", head),
    ("gripper_joints", hand),
]:
    names = cfg.get(key, [])
    if names:
        targets.update(zip(names, values, strict=True))
joints = {p.GetName(): p for p in Usd.PrimRange(robot) if p.IsA(UsdPhysics.Joint)}
for name, val in targets.items():
    p = joints[name]
    angular = p.IsA(UsdPhysics.RevoluteJoint)
    if not angular and not p.IsA(UsdPhysics.PrismaticJoint):
        raise ValueError(name)
    axis = "angular" if angular else "linear"
    degrees = math.degrees(val) if angular else val
    if not p.HasAPI(UsdPhysics.DriveAPI, axis):
        raise ValueError("Missing drive " + name)
    UsdPhysics.DriveAPI(p, axis).GetTargetPositionAttr().Set(degrees)
    # PhysX consumes lower-case joint-state API token when parsing this layer.
    from pxr import Sdf

    p.AddAppliedSchema(f"PhysicsJointStateAPI:{axis}")
    p.CreateAttribute(f"state:{axis}:physics:position", Sdf.ValueTypeNames.Float).Set(degrees)
stage.GetRootLayer().Save()
target_id = instruction.get("target", {}).get("id1")
target = "/Workspace/Objects/" + target_id if isinstance(target_id, str) and target_id else None
if target and not stage.GetPrimAtPath(target):
    target = None
if not stage.GetPrimAtPath(camera).IsA(UsdGeom.Camera):
    raise ValueError("Missing configured camera " + camera)
size = robot_cfg["camera"][camera][:2]
(out.parent / "source.json").write_text(
    json.dumps(
        dict(
            instance=int(inst.name),
            subtask=subtask,
            instruction=instruction,
            camera=camera,
            target=target,
            size=size,
            robot_asset=robot_asset,
            background=scene,
            joint_targets=targets,
        ),
        indent=2,
    )
)
