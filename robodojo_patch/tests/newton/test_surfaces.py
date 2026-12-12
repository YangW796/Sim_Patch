"""World-isolated cloth and liquid updates, including changed fluid topology."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import warp as wp
from pxr import Usd, UsdGeom

from newton_warp.render import Renderer
from rendering.deformation import write_surfaces


def test_surfaces():
    with TemporaryDirectory() as tmp, wp.ScopedDevice("cpu"):
        root = Path(tmp)
        renderer = Renderer()
        stage = Usd.Stage.CreateInMemory()
        UsdGeom.SetStageMetersPerUnit(stage, 1)
        paths = ["/World/envs/env_0/garment/shirt/mesh", "/Particle_Attribute/env_1/tank/Isosurface"]
        meshes = [UsdGeom.Mesh.Define(stage, path) for path in paths]
        pose = np.eye(4)
        pose[2, 3] = 1
        views = [dict(scene_id=i, name="head", size=[32,24], clip=[.005,10], pose=pose.tolist(),
                      K=[[30,0,16],[0,30,12],[0,0,1]]) for i in range(2)]
        (root / "views.json").write_text(json.dumps(views))
        for step in range(3):
            for i, mesh in enumerate(meshes):
                z = step * .1 - .4 * i
                pts = [(-1,-1,z),(1,-1,z),(1,1,z),(-1,1,z)]
                ids = [0,1,2,0,2,3]
                if step == 1 and i == 1:
                    pts.append((0,0,z))
                    ids = [0,1,4,1,2,4,2,3,4,3,0,4]
                mesh.CreatePointsAttr(pts)
                mesh.CreateFaceVertexCountsAttr([3]*(len(ids)//3))
                mesh.CreateFaceVertexIndicesAttr(ids)
            if not step:
                stage.Export(str(root / "scene.usdc"))
            else:
                write_surfaces(root, stage, paths)
                np.save(root / "transforms.npy", np.stack([np.eye(4)]*2))
            renderer(root, "cpu")
            for i, path in enumerate(paths):
                with np.load(root / f"{i}.npz") as frame:
                    np.testing.assert_allclose(frame["depth"], 1 + .4*i - .1*step, atol=1e-5)
                assert json.loads((root / f"{i}.json").read_text()) == {path: 32*24}


if __name__ == "__main__":
    test_surfaces()
    print("Newton dynamic surfaces passed")
