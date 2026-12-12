"""Coincident worlds, different depths, reordered cameras, rigid motion and refit."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import warp as wp
from pxr import Usd, UsdGeom

from newton_warp.render import Renderer


def test_depth():
    with TemporaryDirectory() as tmp, wp.ScopedDevice("cpu"):
        root = Path(tmp)
        renderer = Renderer()
        pose = np.eye(4)
        pose[2,3] = 1
        spec = dict(name="head", size=[32,24], clip=[.005,10], pose=pose.tolist(),
                    K=[[30,0,16],[0,30,12],[0,0,1]])
        for shift in (0., .1):
            stage = Usd.Stage.CreateInMemory()
            UsdGeom.SetStageMetersPerUnit(stage, 1)
            for i in range(2):
                mesh = UsdGeom.Mesh.Define(stage, f"/World/envs/env_{i}/table")
                mesh.CreatePointsAttr([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)])
                mesh.CreateFaceVertexCountsAttr([4])
                mesh.CreateFaceVertexIndicesAttr([0,1,2,3])
                mesh.AddTranslateOp().Set((0,0,shift-.5*i))
            if not shift:
                stage.Export(str(root / "scene.usdc"))
            else:
                cache = UsdGeom.XformCache()
                paths = json.loads((root / "rigid_paths.json").read_text())
                np.save(root / "transforms.npy", np.stack([
                    np.asarray(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(p))) for p in paths
                ]))
            order = [1,0,1]
            (root / "views.json").write_text(json.dumps([dict(spec, scene_id=i) for i in order]))
            renderer(root, "cpu")
            for j,i in enumerate(order):
                with np.load(root / f"{j}.npz") as data:
                    np.testing.assert_allclose(data["depth"], 1+.5*i-shift, atol=1e-5)


if __name__ == "__main__":
    test_depth()
    print("Newton multi-world RGB-D depth and motion passed")
