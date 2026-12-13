"""Check distinct texture identities and independent tints on a shared albedo map."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import warp as wp
from PIL import Image
from pxr import Sdf, Usd, UsdGeom, UsdShade

from newton_warp.render import Renderer


def test_texture_identity():
    with TemporaryDirectory() as tmp, wp.ScopedDevice("cpu"):
        root = Path(tmp)
        stage = Usd.Stage.CreateInMemory()
        UsdGeom.SetStageMetersPerUnit(stage, 1)
        pose = np.eye(4)
        pose[2, 3] = 1
        views = []
        for i in range(4):
            base = f"/World/envs/env_{i}"
            mesh = UsdGeom.Mesh.Define(stage, base + "/card")
            mesh.CreatePointsAttr([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)])
            mesh.CreateFaceVertexCountsAttr([4])
            mesh.CreateFaceVertexIndicesAttr([0,1,2,3])
            file = root / f"{min(i, 2)}.png"
            if i < 2:
                pixels = np.zeros((128, 128, 3), np.uint8)
                pixels[:, :, i + 1] = 255
                Image.fromarray(pixels).save(file)
            elif i == 2:
                Image.new("RGB", (128, 128), "white").save(file)
            material = UsdShade.Material.Define(stage, base + "/material")
            shader = UsdShade.Shader.Define(stage, base + "/material/color")
            if i < 2:
                shader.CreateIdAttr("UsdPreviewSurface")
                sampler = UsdShade.Shader.Define(stage, base + "/material/tex")
                sampler.CreateIdAttr("UsdUVTexture")
                sampler.CreateInput("file", Sdf.ValueTypeNames.Asset).Set(str(file))
                shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).ConnectToSource(
                    sampler.CreateOutput("rgb", Sdf.ValueTypeNames.Float3))
            else:
                shader.SetSourceAsset(Sdf.AssetPath("OmniPBR.mdl"), "mdl")
                shader.CreateInput("diffuse_texture", Sdf.ValueTypeNames.Asset).Set(str(file))
                tint = (0.05, 0.2, 0.7) if i == 2 else (0.7, 0.2, 0.05)
                shader.CreateInput("diffuse_tint", Sdf.ValueTypeNames.Color3f).Set(tint)
            material.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(), "surface")
            UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(material)
            views.append(dict(scene_id=i, size=[32,24], pose=pose.tolist(), clip=[.005,10],
                              K=[[30,0,16],[0,30,12],[0,0,1]]))
        stage.Export(str(root/"scene.usdc"))
        (root/"views.json").write_text(json.dumps(views))
        Renderer()(root, "cpu")
        for i in range(4):
            with np.load(root/f"{i}.npz") as data:
                pixel = data["rgb"][12, 16]
                assert np.argmax(pixel) == (1, 2, 2, 0)[i]


if __name__ == "__main__":
    test_texture_identity()
    print("Newton texture identity passed")
