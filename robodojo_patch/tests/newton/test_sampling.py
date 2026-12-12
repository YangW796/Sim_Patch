"""RGB silhouette coverage must improve without averaging depths or labels."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import warp as wp
from pxr import Usd, UsdGeom, UsdLux

from newton_warp.render import Renderer


def test_sampling():
    with TemporaryDirectory() as tmp, wp.ScopedDevice("cpu"):
        root = Path(tmp)
        stage = Usd.Stage.CreateInMemory()
        UsdGeom.SetStageMetersPerUnit(stage, 1)
        UsdLux.DomeLight.Define(stage, "/sky").CreateIntensityAttr(1500)
        for name, points in [
            ("back", [(-2, -2, -1), (2, -2, -1), (2, 2, -1), (-2, 2, -1)]),
            ("front", [(-1, -1, 0), (1, -1, 0), (-1, 0.58, 0)]),
        ]:
            mesh = UsdGeom.Mesh.Define(stage, "/" + name)
            mesh.CreatePointsAttr(points)
            mesh.CreateFaceVertexCountsAttr([len(points)])
            mesh.CreateFaceVertexIndicesAttr(list(range(len(points))))
            mesh.CreateDisplayColorAttr([(1.0, 1.0, 1.0) if name == "front" else (0.001, 0.001, 0.001)])
        stage.Export(str(root / "scene.usdc"))
        pose = np.eye(4)
        pose[2, 3] = 1
        view = {
            "size": [96, 96],
            "pose": pose.tolist(),
            "clip": [0.005, 10],
            "K": [[90, 0, 48], [0, 90, 48], [0, 0, 1]],
        }
        (root / "views.json").write_text(json.dumps([view]))
        frames = []
        for samples in ("1", "3"):
            with patch.dict("os.environ", DOJO_NEWTON_SSAA=samples):
                Renderer()(root, "cpu")
            with np.load(root / "0.npz") as frame:
                frames.append((frame["rgb"][:, :, 0], frame["depth"]))
        np.testing.assert_allclose(frames[0][1], frames[1][1], atol=1e-5)
        assert set(np.round(frames[1][1], 3).ravel()) == {1.0, 2.0}
        edges = [np.count_nonzero((luma > 35) & (luma < 165)) for luma, _ in frames]
        assert edges[1] > edges[0] + 25, edges
        print("Edge coverage", edges, "center depth unchanged")


if __name__ == "__main__":
    test_sampling()
