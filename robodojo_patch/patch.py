"""Opt-in single-environment RoboDojo capture, installed before backend.load()."""

import json
import os
from pathlib import Path
import shutil
import tempfile

import numpy as np
from worker import RenderWorker


class WarpCapture:
    def __init__(self, num_envs, config, camera_manager, device):
        if num_envs != 1:
            raise ValueError("WarpCapture supports one RoboDojo environment")
        self.manager = camera_manager
        self.worker = None

    def initialize(self, sim):
        import carb

        # Isaac Lab headless explicitly sets updateToUsd=false even with Fabric off.
        self.settings = carb.settings.get_settings()
        self.settings.set_bool("/physics/updateToUsd", True)
        self.settings.set_bool("/physics/updateParticlesToUsd", True)
        if sim.sim.cfg.use_fabric:
            raise RuntimeError("Warp capture requires PhysX writeback to USD")

    def reset(self):
        pass

    def destroy(self):
        if self.worker is not None:
            self.worker.close()
            self.worker = None

    def step(self, env_ids=None, cam_ids=None):
        import omni.usd

        from env.camera_manager.camera_manager import REAL_MAP

        if not self.settings.get_as_bool("/physics/updateToUsd"):
            raise RuntimeError("PhysX USD writeback disabled, refusing stale camera poses")
        if env_ids is not None and list(env_ids) != [0]:
            raise ValueError("Only env 0 is supported")
        m = self.manager
        ids = range(len(m.cameras[0])) if cam_ids is None else cam_ids
        views = []
        for i in ids:
            name = m.camera_names[0][i]
            camera = REAL_MAP[m.camera_config[name].camera.type]
            views.append(
                dict(
                    name=name,
                    size=camera["resolution"],
                    clip=camera["clipping_range"],
                    K=m.get_camera_intrinsics(i, 0).tolist(),
                    pose=m.get_camera_extrinsics(i, 0).tolist(),
                )
            )
        with tempfile.TemporaryDirectory(prefix="dojo-warp-") as tmp:
            root = Path(tmp)
            stage = omni.usd.get_context().get_stage()
            if not stage.Export(str(root / "scene.usdc")):
                raise RuntimeError("Cannot export native USD stage")
            if os.environ.get("DOJO_SNAPSHOT"):
                target = Path(os.environ["DOJO_SNAPSHOT"])
                if not target.exists():
                    shutil.copyfile(root / "scene.usdc", target)
            (root / "views.json").write_text(json.dumps(views))
            if self.worker is None:
                self.worker = RenderWorker()
            try:
                self.worker.render(root)
            except BaseException:
                self.destroy()
                raise
            if os.environ.get("DOJO_MATERIAL_REPORT"):
                target = Path(os.environ["DOJO_MATERIAL_REPORT"])
                if not target.exists():
                    shutil.copyfile(root / "materials.json", target)
            self.particle_pixels = {}
            result = []
            for i, view in enumerate(views):
                self.particle_pixels[view["name"]] = json.loads((root / f"{i}.json").read_text())
                with np.load(root / f"{i}.npz") as data:
                    result.append(
                        {
                            "rgb": [dict(data=data["rgb"], info=view)],
                            "distance_to_image_plane": [dict(data=data["depth"][..., None], info=view)],
                        }
                    )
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
        from catalog import layouts

        from env.environment.base_env import BaseEnv
        from env.scene_manager.objects import geometry

        task = config.eval_cfg.task_name
        if any(name == task and kind == "fluid" for name, kind, _ in layouts(backend.ROOT, particles=True)):
            from containers import bind_container_colliders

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
