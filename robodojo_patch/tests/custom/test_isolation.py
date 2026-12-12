"""Two coincident surfaces at different depths must only appear in their own camera batch."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from pxr import Usd, UsdGeom

from custom_warp.render import render_snapshot


def test_scene_isolation():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        stage = Usd.Stage.CreateNew(str(root / "scene.usdc"))
        UsdGeom.SetStageMetersPerUnit(stage, 1)
        for i, z in enumerate((0, -.5)):
            mesh = UsdGeom.Mesh.Define(stage, f"/World/envs/env_{i}/table")
            mesh.CreatePointsAttr([(-1, -1, z), (1, -1, z), (1, 1, z), (-1, 1, z)])
            mesh.CreateFaceVertexCountsAttr([4])
            mesh.CreateFaceVertexIndicesAttr([0, 1, 2, 3])
        stage.GetRootLayer().Save()
        del mesh, stage
        pose = np.eye(4)
        pose[2, 3] = 1
        spec = dict(name="head", size=[32, 24], clip=[.005, 10], pose=pose.tolist(),
                    K=[[30, 0, 16], [0, 30, 12], [0, 0, 1]])
        order = [1, 0, 1, None]
        (root / "views.json").write_text(json.dumps([dict(spec, scene_id=i) for i in order]))
        render_snapshot(root, "cpu")
        for i, expected in enumerate([1.5, 1., 1.5, 1.]):
            with np.load(root / f"{i}.npz") as data:
                np.testing.assert_allclose(data["depth"][12, 16], expected, atol=1e-5)


if __name__ == "__main__":
    test_scene_isolation()
    print("Scene selection and legacy unfiltered capture passed")
