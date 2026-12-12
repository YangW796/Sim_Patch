"""Check an occluder's offset shadow independently from its camera silhouette."""

import numpy as np
from pxr import Usd, UsdGeom, UsdLux
from render_stage import render

stage = Usd.Stage.CreateInMemory()
UsdGeom.SetStageMetersPerUnit(stage, 1.0)


def quad(path, bounds, z):
    x, y = bounds
    mesh = UsdGeom.Mesh.Define(stage, path)
    mesh.GetPointsAttr().Set([(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)])
    mesh.GetFaceVertexCountsAttr().Set([4])
    mesh.GetFaceVertexIndicesAttr().Set([0, 1, 2, 3])
    mesh.GetDisplayColorAttr().Set([(1, 1, 1)])
    return mesh


quad("/Plane", (2, 2), -2)
block = quad("/Block", (0.22, 0.22), -1.4)
light = UsdLux.SphereLight.Define(stage, "/Light")
light.AddTranslateOp().Set((1, 0.4, 0))
cam = UsdGeom.Camera.Define(stage, "/Camera")
cam.GetFocalLengthAttr().Set(10)
cam.GetHorizontalApertureAttr().Set(20)
cam.GetVerticalApertureAttr().Set(20)


def frame(samples):
    return render(stage, "/Camera", Usd.TimeCode.Default(), 96, 96, "cpu", supersample=samples)[:2]


on, depth = frame(3)
single, center = frame(1)
np.testing.assert_allclose(depth, center, rtol=1e-6, atol=1e-6)
block.CreateVisibilityAttr().Set("invisible")
off, empty = frame(3)
on_receiver = np.isclose(depth, 2) & np.isclose(empty, 2)
shadow = (off[..., 0].astype(float) - on[..., 0]) > 35
assert (shadow & on_receiver).sum() > 20
assert np.any(single != on)
print(
    "Receiver shadow pixels:", (shadow & on_receiver).sum(), "SSAA changes pixels with center depth preserved"
)
