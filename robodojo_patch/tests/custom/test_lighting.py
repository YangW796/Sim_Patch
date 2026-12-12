"""Small calibrated scene. Only the lighting changes between captures."""

import os

import numpy as np
import warp as wp
from pxr import Sdf, Usd, UsdGeom, UsdLux, UsdShade

from custom_warp.render import capture
from custom_warp.scene_mesh import Scene

wp.init()
stage = Usd.Stage.CreateInMemory()
UsdGeom.SetStageMetersPerUnit(stage, 1)
time = Usd.TimeCode.Default()
pose = np.eye(4)
pose[2, 3] = 1
spec = dict(name="light", size=(96, 96), pose=pose, clip=(0.005, 10), K=[[90, 0, 48], [0, 90, 48], [0, 0, 1]])


def plane(name, x, z, width):
    mesh = UsdGeom.Mesh.Define(stage, name)
    mesh.CreatePointsAttr([(x + u * width, v * width, z) for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]])
    mesh.CreateFaceVertexCountsAttr([4])
    mesh.CreateFaceVertexIndicesAttr([0, 1, 2, 3])
    return mesh


def frame():
    return capture(Scene(stage, time, "cpu"), spec, 3)


os.environ["DOJO_WARP_EV"] = "0"
base = plane("/plane", 0, 0, 1)
mat = UsdShade.Material.Define(stage, "/material")
shader = UsdShade.Shader.Define(stage, "/material/surface")
shader.CreateIdAttr("UsdPreviewSurface")
rough = shader.CreateInput("roughness", Sdf.ValueTypeNames.Float)
rough.Set(0.5)
mat.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(), "surface")
UsdShade.MaterialBindingAPI.Apply(base.GetPrim()).Bind(mat)
dark, z = frame()
dome = UsdLux.DomeLight.Define(stage, "/dome")
dome.CreateIntensityAttr(1000)
sky, z2 = frame()
assert sky.mean() > dark.mean() + 10
light = UsdLux.RectLight.Define(stage, "/key")
light.AddTranslateOp().Set((0.5, 0, 1))
light.CreateWidthAttr(0.5)
light.CreateHeightAttr(0.25)
light.CreateIntensityAttr(9000)
lit, z3 = frame()
light.CreateExposureAttr(1)
bright, z4 = frame()
assert bright.mean() > lit.mean() > sky.mean()
for depth in (z2, z3, z4):
    np.testing.assert_array_equal(z, depth)
rough.Set(0.85)
matte, _ = frame()
assert np.max(np.abs(matte.astype(int) - bright)) > 3
plane("/blocker", 0, 0.25, 0.06)
shadow, new_z = frame()
# The shadow extends left of the visible blocker toward x=-0.17 m.
assert new_z[48, 33] == 1 and shadow[48, 33, 0] + 10 < matte[48, 33, 0]
assert np.unique(shadow[48, 22:36, 0]).size > 5
print("Lighting, roughness, penumbra and depth checks passed")
