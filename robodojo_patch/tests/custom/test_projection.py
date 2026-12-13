"""A 20 cm square at 1 m. Check the off-centre pixel and optical depth."""

from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import warp as wp
from pxr import Usd, UsdGeom, UsdShade

from custom_warp.render import capture
from custom_warp.scene_mesh import Scene
from dojo_runtime.catalog import dojo_root
from rendering.albedo import mdl_albedo, mdl_defaults, srgb
from rendering.surface import TextureCache

wp.init()
stage = Usd.Stage.CreateInMemory()
UsdGeom.SetStageMetersPerUnit(stage, 1)
mesh = UsdGeom.Mesh.Define(stage, "/plane")
mesh.CreatePointsAttr([(0.1, -0.1, 0), (0.3, -0.1, 0), (0.3, 0.1, 0), (0.1, 0.1, 0)])
mesh.CreateFaceVertexCountsAttr([4])
mesh.CreateFaceVertexIndicesAttr([0, 1, 2, 3])
pose = np.eye(4)
pose[2, 3] = 1.0
spec = dict(
    name="test", size=(640, 480), pose=pose, clip=(0.005, 10), K=[[300, 0, 320], [0, 300, 240], [0, 0, 1]]
)
for shift in [0.0, 0.1]:
    pose[0, 3] = shift
    _, depth = capture(Scene(stage, Usd.TimeCode.Default(), "cpu"), spec, 1)
    y, x = np.where(depth > 0)
    assert abs(x.mean() - (380 - 300 * shift)) < 1 and abs(y.mean() - 240) < 1
    np.testing.assert_allclose(depth[y, x], 1.0, atol=1e-5)
    print("projected", x.mean(), y.mean(), "depth", depth[y, x].mean())

# The native bowl uses a texture stored *inside* a USDZ file.
with TemporaryDirectory() as tmp:
    root = Path(tmp)
    bowl = dojo_root() / "Assets/Object/RoboDojo/Rigid/bowl/00009/object.usdz"
    Usd.Stage.Open(str(bowl)).Export(str(root / "scene.usdc"))
    pose[0, 3], pose[2, 3] = 0.0, 0.4
    asset = Scene(Usd.Stage.Open(str(root / "scene.usdc")), Usd.TimeCode.Default(), "cpu")
    rgb, depth = capture(asset, spec, 1)
    assert np.count_nonzero(depth) > 500 and rgb.std() > 1 and any(row[1] for row in asset.materials)
    print("bowl hits", np.count_nonzero(depth))

# Offscreen checks for the native table, MDL variants and a non-JPEG package member.

assets = dojo_root() / "Assets"
table = assets / "Material/material_0122/Mahogany_Planks.mdl"
_, texture = mdl_defaults(str(table), "Mahogany_Planks")
assert texture and Path(texture).samefile(table.with_name("Mahogany_Planks_BaseColor.png"))
cache = TextureCache(limit=4 * 1024**2)
watch = assets / "Object/RoboDojo/Rigid/watch/00000/object.usdz"
path = f"{watch}[SubUSDs/textures/Screen.psd]"
pixels, _ = cache.read(path, False)
assert pixels.shape == (476, 508, 3) and cache.read(path, False)[0] is pixels
number = assets / "Object/RoboDojo/Rigid/number/00029/object.usdz"
color, _ = mdl_defaults(f"{number}[SubUSDs/materials/ABS_Soft_Leather.mdl]", "ABS_Soft_Leather_Pop_Orange")
assert color[0] > color[1] > color[2]
np.testing.assert_allclose(srgb([0.02] * 3), [0.151704] * 3, atol=1e-5)
print("table, USDZ PSD, cache, variant color and sRGB checks passed")

# The rail and darker fittings share a white painted-metal texture.
for variant in ("00000", "00001"):
    stage = Usd.Stage.Open(str(assets / "Object/RoboDojo/Dynamic/conveyor" / variant / "object.usdz"))
    rails = [UsdShade.Shader(p) for p in stage.Traverse()
             if p.IsA(UsdShade.Shader) and "MetalPainted_Blue" in str(p.GetPath())]
    assert rails, variant
    for shader in rails:
        tint, texture = mdl_albedo(shader)
        assert texture and "White_Glossy_A_Albedo" in texture
        assert tint[2] > tint[1] > tint[0]
        np.testing.assert_allclose(tint, srgb(shader.GetInput("diffuse_tint").Get()))
