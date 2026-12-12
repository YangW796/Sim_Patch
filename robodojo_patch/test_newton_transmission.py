"""Two panes over different backgrounds. Check RGB, world isolation and first-hit depth."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import warp as wp
from pxr import Sdf, Usd, UsdGeom, UsdLux, UsdShade

from newton_warp.render import Renderer


def test_transmission():
    with TemporaryDirectory() as tmp, wp.ScopedDevice("cpu"):
        root = Path(tmp)
        stage = Usd.Stage.CreateInMemory()
        UsdGeom.SetStageMetersPerUnit(stage, 1)
        UsdLux.DomeLight.Define(stage, "/sky").CreateIntensityAttr(1000)
        pose = np.eye(4)
        pose[2, 3] = 1
        views = []
        for i in range(2):
            base = f"/World/envs/env_{i}"
            mat = UsdShade.Material.Define(stage, base + "/glass")
            shader = UsdShade.Shader.Define(stage, base + "/glass/shader")
            shader.CreateIdAttr("UsdPreviewSurface")
            shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set((1.0, 1.0, 1.0))
            shader.CreateInput("opacity", Sdf.ValueTypeNames.Float).Set(0.12)
            mat.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(), "surface")
            for j, z in enumerate((0.0, 0.25, 0.50)):
                mesh = UsdGeom.Mesh.Define(stage, base + f"/layer{j}")
                size = 1 if j == 0 else 0.12
                mesh.CreatePointsAttr(
                    [(size * x, size * y, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                )
                mesh.CreateFaceVertexCountsAttr([4])
                mesh.CreateFaceVertexIndicesAttr([0, 1, 2, 3])
                if j:
                    UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(mat)
                else:
                    mesh.CreateDisplayColorAttr([(1.0 - i, 0.0, float(i))])
            views.append(
                {
                    "scene_id": i,
                    "size": [64, 48],
                    "pose": pose.tolist(),
                    "clip": [0.005, 10],
                    "K": [[50, 0, 32], [0, 50, 24], [0, 0, 1]],
                }
            )
        stage.Export(str(root / "scene.usdc"))
        (root / "views.json").write_text(json.dumps(views))
        Renderer()(root, "cpu")
        for i in range(2):
            with np.load(root / f"{i}.npz") as data:
                rgb = data["rgb"][24].astype(float)
                np.testing.assert_allclose(data["depth"][24, [32, 42, 55]], [0.5, 0.5, 1.0], atol=1e-5)
                assert rgb[32, i * 2] > rgb[32, 1] + 60, rgb[32]
                assert rgb[32, 1] > rgb[42, 1] > rgb[55, 1], rgb[[32, 42, 55]]
                print("world", i, "two panes, one pane, clear", rgb[[32, 42, 55]].tolist())


if __name__ == "__main__":
    test_transmission()
