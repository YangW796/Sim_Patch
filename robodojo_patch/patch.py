"""Opt-in per-environment RoboDojo capture, installed before backend.load()."""

import json
import os
import shutil
import tempfile
from pathlib import Path

import numpy as np

from dojo_runtime.worker import RenderWorker


class WarpCapture:
    def __init__(self, num_envs, config, camera_manager, device):
        self.num_envs = num_envs
        self.manager = camera_manager
        self.worker = None
        self.rigid_paths = None

    def initialize(self, sim):
        import carb

        # Isaac Lab headless explicitly sets updateToUsd=false even with Fabric off.
        self.settings = carb.settings.get_settings()
        self.settings.set_bool("/physics/updateToUsd", True)
        self.settings.set_bool("/physics/updateParticlesToUsd", True)
        if sim.sim.cfg.use_fabric:
            raise RuntimeError("Warp capture requires PhysX writeback to USD")

    def reset(self):
        self.destroy()

    def destroy(self):
        self.rigid_paths = None
        if self.worker is not None:
            self.worker.close()
            self.worker = None

    def step(self, env_ids=None, cam_ids=None):
        import omni.usd
        from env.camera_manager.camera_manager import REAL_MAP

        if not self.settings.get_as_bool("/physics/updateToUsd"):
            raise RuntimeError("PhysX USD writeback disabled, refusing stale camera poses")
        selected = list(range(self.num_envs)) if env_ids is None else list(env_ids)
        if not selected or any(not 0 <= i < self.num_envs for i in selected):
            raise ValueError("Invalid environment selection")
        m = self.manager
        ids = list(range(len(m.cameras[0]))) if cam_ids is None else list(cam_ids)
        if not ids:
            return []
        result = [dict(rgb=[], distance_to_image_plane=[]) for _ in ids]
        self.particle_pixels = {}
        with tempfile.TemporaryDirectory(prefix="dojo-warp-") as tmp:
            root = Path(tmp)
            stage = omni.usd.get_context().get_stage()
            if self.rigid_paths is None:
                if not stage.Export(str(root / "scene.usdc")):
                    raise RuntimeError("Cannot export native USD stage")
                if os.environ.get("DOJO_SNAPSHOT"):
                    target = Path(os.environ["DOJO_SNAPSHOT"])
                    if not target.exists():
                        shutil.copyfile(root / "scene.usdc", target)
            else:
                # Fixed rigid layout. Fetch live PhysX writeback, never reuse an old pose.
                from pxr import UsdGeom
                cache = UsdGeom.XformCache()
                matrices = []
                for path in self.rigid_paths:
                    prim = stage.GetPrimAtPath(path)
                    if not prim:
                        self.destroy()
                        raise RuntimeError(f"Missing rigid mesh {path}. Reset capture after layout changes.")
                    matrices.append(np.asarray(cache.GetLocalToWorldTransform(prim)))
                np.save(root / "transforms.npy", np.stack(matrices))
                from rendering.deformation import write_surfaces
                write_surfaces(root, stage, self.rigid_paths)
            requests = []
            for index in selected:
                env_id = int(index)
                views = []
                for i in ids:
                    name = m.camera_names[env_id][i]
                    camera = REAL_MAP[m.camera_config[name].camera.type]
                    views.append(
                        dict(
                            name=name,
                            scene_id=env_id if self.num_envs > 1 else None,
                            size=camera["resolution"],
                            clip=camera["clipping_range"],
                            K=m.get_camera_intrinsics(i, env_id).tolist(),
                            pose=m.get_camera_extrinsics(i, env_id).tolist(),
                        )
                    )
                requests.extend(views)
            (root / "views.json").write_text(json.dumps(requests))
            if self.worker is None:
                self.worker = RenderWorker()
            try:
                self.worker.render(root)
                paths = root / "rigid_paths.json"
                if paths.exists():
                    self.rigid_paths = json.loads(paths.read_text())
            except BaseException:
                self.destroy()
                raise
            if os.environ.get("DOJO_MATERIAL_REPORT"):
                target = Path(os.environ["DOJO_MATERIAL_REPORT"])
                if not target.exists():
                    shutil.copyfile(root / "materials.json", target)
            for n, view in enumerate(requests):
                i = n % len(ids)
                key = view["name"] if self.num_envs == 1 else (view["scene_id"], view["name"])
                self.particle_pixels[key] = json.loads((root / f"{n}.json").read_text())
                with np.load(root / f"{n}.npz") as data:
                    result[i]["rgb"].append(dict(data=data["rgb"], info=view))
                    result[i]["distance_to_image_plane"].append(dict(data=data["depth"][..., None], info=view))
            return result


def install(backend):
    original = backend.build_config

    def launch():
        if backend._APP is None:
            from isaacsim import SimulationApp

            flags = [
                "--/exts/omni.kit.registry.nucleus/registryEnabled=false",
                "--/exts/omni.kit.renderer.core/autostartRenderer=false",
                "--/exts/omni.kit.renderer.core/present/enabled=false",
                "--/app/renderer/enabled=false",
                "--/app/vulkan=false",
                "--/app/window/enabled=false",
                "--/isaaclab/cameras_enabled=false",
                "--/physics/updateToUsd=true",
                "--/app/enableStdoutOutput=true",
            ]
            experience = backend.ROOT / "third_party/IsaacLab/apps/isaaclab.python.headless.kit"
            backend._APP = SimulationApp(
                dict(headless=True, multi_gpu=False, extra_args=flags), experience=str(experience)
            )
        return backend._APP

    def build(*args, **kwargs):
        config, count = original(*args, **kwargs)
        bind_headless_imports()
        config.sim.device = "cpu"
        config.sim.use_fabric = False
        from env.environment.base_env import BaseEnv
        from env.scene_manager.objects import geometry

        from dojo_runtime.catalog import layouts

        task = config.eval_cfg.task_name
        if any(name == task and kind == "fluid" for name, kind, _ in layouts(backend.ROOT, particles=True)):
            from dojo_runtime.containers import bind_container_colliders

            bind_container_colliders()
        BaseEnv.render = lambda self: None
        reference = geometry.add_reference_to_stage

        def local_reference(usd_path, prim_path):
            if str(usd_path).endswith("/camera_stand/00000/object.usd"):
                usd_path = os.environ["DOJO_LOCAL_STAND"]
            return reference(usd_path=usd_path, prim_path=prim_path)

        geometry.add_reference_to_stage = local_reference
        return config, count

    backend.launch_app = launch
    backend.build_config = build


def bind_headless_imports():
    # Only the isolated probe process sees these optional Kit dependencies.
    import sys
    import types

    import omni.kit.commands
    import omni.usd
    from pxr import Gf, UsdGeom, UsdShade

    def provide(name, **attrs):
        module = types.ModuleType(name)
        vars(module).update(attrs)
        sys.modules[name] = module

    class Pinhole:
        def __init__(self, prim_path, resolution, frequency):
            self.prim_path = prim_path
            self.cam = UsdGeom.Camera.Define(omni.usd.get_context().get_stage(), prim_path)

        def set_lens_distortion_model(self, model):
            if model != "pinhole":
                raise NotImplementedError(model)

        def set_local_pose(self, position, orientation, axes):
            if axes != "usd":
                raise NotImplementedError(axes)
            xf = Gf.Matrix4d().SetRotate(Gf.Quatd(*orientation))
            xf.SetTranslateOnly(Gf.Vec3d(*position))
            self.cam.MakeMatrixXform().Set(xf)

        def set_focal_length(self, value):
            self.cam.CreateFocalLengthAttr(value)

        def set_horizontal_aperture(self, value, _):
            self.cam.CreateHorizontalApertureAttr(value)

        def set_vertical_aperture(self, value, _):
            self.cam.CreateVerticalApertureAttr(value)

        def set_clipping_range(self, near_distance, far_distance):
            self.cam.CreateClippingRangeAttr(Gf.Vec2f(near_distance, far_distance))

    def material(mtl_url, mtl_name, mtl_path):
        omni.kit.commands.execute(
            "CreateMdlMaterialPrim", mtl_url=mtl_url, mtl_name=mtl_name, mtl_path=mtl_path
        )
        return UsdShade.Material.Get(omni.usd.get_context().get_stage(), mtl_path)

    provide("isaacsim.sensors.camera", Camera=Pinhole)
    provide("isaacsim.replicator.behavior.utils.scene_utils", create_mdl_material=material)
    provide("env.camera_manager.capture.tiled_capture_manager", TiledCaptureManager=WarpCapture)
