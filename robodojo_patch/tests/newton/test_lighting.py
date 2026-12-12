"""Opposite area lights in two translated worlds must cast opposite shadows."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import warp as wp
from pxr import Usd, UsdGeom, UsdLux

from newton_warp.render import Renderer


def test_lights():
    with TemporaryDirectory() as tmp, wp.ScopedDevice("cpu"):
        root = Path(tmp)
        stage = Usd.Stage.CreateInMemory()
        UsdGeom.SetStageMetersPerUnit(stage, 1)
        views = []
        for i, sign in enumerate((1, -1)):
            base = f"/World/envs/env_{i}"
            UsdGeom.Xform.Define(stage, base).AddTranslateOp().Set((i*6, 0, 0))
            for name, h, r in (("floor", 0, 1), ("block", .25, .06)):
                plane = UsdGeom.Mesh.Define(stage, base+"/"+name)
                plane.CreatePointsAttr([(-r,-r,h), (r,-r,h), (r,r,h), (-r,r,h)])
                plane.CreateFaceVertexCountsAttr([4])
                plane.CreateFaceVertexIndicesAttr([0,1,2,3])
            key = UsdLux.RectLight.Define(stage, base+"/key")
            key.AddTranslateOp().Set((sign*.5, 0, 1))
            key.CreateWidthAttr(.3)
            key.CreateHeightAttr(.2)
            key.CreateIntensityAttr(30000)
            pose = np.eye(4)
            pose[:3, 3] = (i*6, 0, 1)
            views.append(dict(scene_id=i, size=(96,96), pose=pose.tolist(), clip=(.005,10),
                              K=[[90,0,48],[0,90,48],[0,0,1]]))
        stage.Export(str(root/"scene.usdc"))
        (root/"views.json").write_text(json.dumps(views))
        Renderer()(root, "cpu")
        for i, sign in enumerate((1, -1)):
            with np.load(root/f"{i}.npz") as data:
                row = data["rgb"][48,:,0].astype(float)
                shadow, lit = 48 - sign*15, 48 + sign*15
                print("world", i, "shadow", row[shadow], "lit", row[lit])
                assert row[shadow] + 10 < row[lit]
                assert np.unique(row[48-sign*np.arange(10,25)]).size >= 4
                np.testing.assert_allclose(data["depth"][48,[shadow,lit]], 1., atol=1e-5)


if __name__ == "__main__":
    test_lights()
