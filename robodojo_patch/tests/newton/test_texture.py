"""Equal-size textures differing between Newton's sparse samples must remain distinct."""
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
        for i in range(2):
            base = f"/World/envs/env_{i}"
            mesh = UsdGeom.Mesh.Define(stage, base + "/card")
            mesh.CreatePointsAttr([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)])
            mesh.CreateFaceVertexCountsAttr([4])
            mesh.CreateFaceVertexIndicesAttr([0,1,2,3])
            pixels = np.zeros((128,128,3), np.uint8)
            pixels[:,:,i+1] = 255
            file = root / f"{i}.png"
            Image.fromarray(pixels).save(file)
            material = UsdShade.Material.Define(stage, base + "/material")
            shader = UsdShade.Shader.Define(stage, base + "/material/color")
            shader.CreateIdAttr("UsdPreviewSurface")
            sampler = UsdShade.Shader.Define(stage, base + "/material/tex")
            sampler.CreateIdAttr("UsdUVTexture")
            sampler.CreateInput("file", Sdf.ValueTypeNames.Asset).Set(str(file))
            shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).ConnectToSource(
                sampler.CreateOutput("rgb", Sdf.ValueTypeNames.Float3))
            material.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(), "surface")
            UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(material)
            views.append(dict(scene_id=i, size=[32,24], pose=pose.tolist(), clip=[.005,10],
                              K=[[30,0,16],[0,30,12],[0,0,1]]))
        stage.Export(str(root/"scene.usdc"))
        (root/"views.json").write_text(json.dumps(views))
        Renderer()(root, "cpu")
        for i in range(2):
            with np.load(root/f"{i}.npz") as data:
                assert np.argmax(data["rgb"][12,16]) == i+1


if __name__ == "__main__":
    test_texture_identity()
    print("Newton texture identity passed")
