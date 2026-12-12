"""Single-process ARX X5 probe. Keep Kit imports after application startup."""

import importlib
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(os.environ["ROBODOJO_ROOT"]).resolve()
CAMERAS = {"front": "cam_head", "wrist_left": "cam_left_wrist", "wrist_right": "cam_right_wrist"}
_APP = None
launch_app = None  # Bound by patch.install before loading the simulator.


def build_config(task_name):
    from omegaconf import OmegaConf

    # Kit and the benchmark can both provide top-level modules called utils.
    for key in list(sys.modules):
        if key.split(".")[0] in {"task", "env", "utils"}:
            sys.modules.pop(key)
    from env.global_configs import BENCHMARK, ENV_CONFIG_PATH
    from utils.load_file import load_yaml
    from utils.pipeline_utils import process_config, process_randomization

    registry = importlib.import_module(f"task.{BENCHMARK}.task_registry")
    directory = Path(ENV_CONFIG_PATH)
    cfg = load_yaml(str(directory / "arx_x5.yml"))
    cfg.update(
        task_name=task_name, num_envs=1, config_name="arx_x5", seed=0, additional_info="", policy_name="agent"
    )
    data = {
        k: load_yaml(str(directory / k / (cfg["config"][k] + ".yml")))
        for k in ("sim", "scene", "camera", "robot")
    }
    task_path = registry.task_config_path(str(ROOT / "task" / BENCHMARK / "config"), task_name)
    conf = OmegaConf.create(dict(data, task_env=load_yaml(task_path), eval_cfg=cfg, deploy_cfg={}))
    conf.sim.scene.num_envs = 1
    conf.sim.seed = [0]
    conf.camera.default_frequency = int(cfg.get("observation", {}).get("collect_freq", 0) or 0)
    for name in CAMERAS.values():
        if name in conf.camera.annotator:
            conf.camera.annotator[name].setdefault(
                "distance_to_image_plane_capture", dict(type="distance_to_image_plane", device="cpu")
            )
    conf, count = process_config(process_randomization(conf), task_name=task_name)
    conf.eval_cfg.eval_num = count
    return conf, count


def load(task, index):
    os.chdir(ROOT)
    sys.path[:0] = [str(ROOT), str(ROOT / "XPolicyLab")]
    app = launch_app()
    native_env = None
    try:
        cfg, _ = build_config(task)
        from env.seed_manager.seed_manager import SeedManager
        from task.RoboDojo.task_registry import load_task_class

        _, factory = load_task_class(task)
        native_env = factory(cfg, app)
        seeds = SeedManager(cfg.eval_cfg)
        seeds.init_eval()
        if not 0 <= index < len(seeds.seed_list):
            raise ValueError(f"Layout index {index} outside [0, {len(seeds.seed_list)})")
        for offset in range(min(3, len(seeds.seed_list))):
            layout = seeds.seed_list[(index + offset) % len(seeds.seed_list)]
            native_env.success = [True]
            native_env.end_flag = [False]
            native_env.take_action_cnt = [0]
            native_env.unstable_envs = set()
            native_env.episode_nums = 1
            scene = native_env.scene_manager
            scene.layout_manager.set_saved_layout(0, seeds.get_seed_scene_info(layout))
            native_env.reset(seed=[layout])
            scene.apply_saved_poses(env_idx_list=[0])
            native_env.render()
            success, unstable = scene.layout_manager.check_layout_stability(native_env)
            if success and 0 not in unstable and native_env.success[0]:
                break
        else:
            raise RuntimeError("No stable layout")
        for _ in range(200):
            native_env.sim_step()
        native_env.robot_manager.set_origin_endpose()
        native_env.robot_manager.set_robot_init_state()
        native_env.reward_manager.init_state()
        return Probe(native_env, cfg, layout)
    except BaseException:
        close(native_env)
        raise


def close(env):
    global _APP
    try:
        if env is not None:
            env.close()
    finally:
        if _APP is not None:
            app, _APP = _APP, None
            app.close()


class Probe:
    def __init__(self, env, cfg, layout):
        self.task_env, self.config, self.layout_id = env, cfg, layout
        self.dt = float(env.dt)
        names = list(env.camera_manager.camera_names[0])
        self.camera_ids = {key: names.index(value) for key, value in CAMERAS.items()}

    def capture(self, name):
        record = self.task_env.capture_manager.step(cam_ids=[self.camera_ids[name]])[0]
        color = record["rgb"][0]
        return SimpleNamespace(
            rgb=color["data"],
            depth=record["distance_to_image_plane"][0]["data"][..., 0],
            world_from_camera=np.asarray(color["info"]["pose"]),
        )

    def lift_right(self):
        env = self.task_env
        manager = env.robot_manager
        arm = next(r for r in manager.robot_list if r.type == "target" and r.arm_name == "right_arm")

        def pose():
            return np.array(manager.get_real_endpose(arm, env_idx_list=[0])[0], dtype=float)

        start = pose()
        goal = start.copy()
        goal[2] += 0.02
        response = manager.solve_ik(target_pose=goal.tolist(), env_idx=0, robot=arm)
        if response.get("status") != "Success":
            raise RuntimeError("Right wrist IK failed")
        joints = np.asarray(response["joint_value"], dtype=float)
        robot = manager.robot_key[manager.robot_list.index(arm)]
        limits = np.asarray(robot.data.joint_pos_limits[0].cpu())[arm.arm_joint_indices]
        if not np.all((joints >= limits[:, 0] - 0.001) & (joints <= limits[:, 1] + 0.001)):
            raise RuntimeError("Right wrist joint limits exceeded")
        target = np.clip(joints, limits[:, 0] + 0.0001, limits[:, 1] - 0.0001)
        controls = manager.control_manager
        for _ in range(250):
            q = float(manager.get_end_effector_real_val(arm, env_idx_list=[0])[0][0])
            ratio, bias = arm.gripper_move["mimic"][1:3]
            command = {
                manager.process_name(arm.arm_name): dict(position=target.tolist()),
                manager.process_name(arm.gripper_name): dict(position=[q, q * ratio + bias]),
            }
            controls.push([0], [[command]])
            while controls.get_empty([0]) == []:
                env.step(meta_control_list=controls.pop([0]))
                env.sim_step(render=False)
            delta = float(np.linalg.norm(pose()[:3] - start[:3]))
            if delta >= 0.015:
                break
        return delta

    def close(self):
        close(self.task_env)
