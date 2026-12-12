"""A red card outside the primary frustum is visible only in the floor bounce."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import warp as wp
from pxr import Usd, UsdGeom, UsdLux


def sample(root, backend, sign):
    stage = Usd.Stage.CreateInMemory()
    UsdGeom.SetStageMetersPerUnit(stage, 1)
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdLux.DomeLight.Define(stage, "/sky").CreateIntensityAttr(4000)
    for name, center, height, half, color in [
        ("floor", 0.0, 0.0, 1.0, (0.03, 0.03, 0.03)),
        ("card", 0.22 * sign, 0.5, 0.075, (1.0, 0.001, 0.001)),
    ]:
        mesh = UsdGeom.Mesh.Define(stage, "/" + name)
        mesh.CreatePointsAttr(
            [(center + x * half, y * half, height) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        )
        mesh.CreateFaceVertexCountsAttr([4])
        mesh.CreateFaceVertexIndicesAttr([0, 1, 2, 3])
        mesh.CreateDisplayColorAttr([color])
    pose = np.eye(4)
    pose[2, 3] = 1.0
    spec = dict(
        name="reflection",
        size=[128, 96],
        clip=[0.005, 10],
        pose=pose.tolist(),
        K=[[250, 0, 64], [0, 250, 48], [0, 0, 1]],
    )
    stage.Export(str(root / "scene.usdc"))
    (root / "views.json").write_text(json.dumps([spec]))
    if backend == "newton":
        from newton_warp.render import Renderer

        Renderer()(root, "cpu")
    else:
        from custom_warp.render import render_snapshot

        render_snapshot(root, "cpu")
    with np.load(root / "0.npz") as f:
        np.testing.assert_allclose(f["depth"], 1.0, atol=1e-5)
        rgb = f["rgb"].astype(float)
        red = rgb[:, :, 0] - rgb[:, :, 1]
        centers = [red[43:54, x - 4 : x + 5].mean() for x in [27, 101]]
        print(backend, sign, centers)
        assert sign * (centers[1] - centers[0]) > 10


if __name__ == "__main__":
    with wp.ScopedDevice("cpu"):
        for sign in [-1, 1]:
            with TemporaryDirectory() as folder:
                sample(Path(folder), sys.argv[1], sign)
