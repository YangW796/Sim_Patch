"""Projection regression on an analytic plane, using the same renderer entry."""

import argparse

import numpy as np
from pxr import Gf, Sdf, Usd, UsdGeom

from render_stage import render


def check(device):
    stage = Usd.Stage.CreateInMemory()
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    mesh = UsdGeom.Mesh.Define(stage, "/Target")
    mesh.GetPointsAttr().Set([(-1, -1, -2), (1, -1, -2), (1, 1, -2), (-1, 1, -2)])
    mesh.GetFaceVertexCountsAttr().Set([4])
    mesh.GetFaceVertexIndicesAttr().Set([0, 1, 2, 3])
    mesh.GetDisplayColorAttr().Set([(1, 0, 0)])
    cam = UsdGeom.Camera.Define(stage, "/Camera")
    cam.GetClippingRangeAttr().Set((0.1, 10))
    cam.GetFocalLengthAttr().Set(10)
    cam.GetHorizontalApertureAttr().Set(20)
    cam.GetVerticalApertureAttr().Set(20)
    pose = cam.AddTranslateOp()
    for x, expected_center in [(0, 31.5), (0.5, 23.5)]:
        pose.Set(Gf.Vec3d(x, 0, 0))
        rgb, depth, triangles = render(stage, "/Camera", Usd.TimeCode.Default(), 64, 64, device)
        rows, cols = np.nonzero(depth)
        assert triangles == 2 and len(rows) == 32 * 32
        np.testing.assert_allclose(depth[rows, cols], 2, atol=1e-5)
        np.testing.assert_allclose((rows.mean(), cols.mean()), (31.5, expected_center))
        assert rgb[32, 32, 0] > 0 and not rgb[..., 1:].any()
    # A front-facing unit square must cover equal extents in the two pixel axes.
    head = UsdGeom.Camera.Define(stage, "/robot/base_link/head_camera")
    prefix = "omni:lensdistortion:opencvPinhole:"
    for key, value in dict(fx=46.168, fy=61.712, cx=31.5, cy=23.5).items():
        head.GetPrim().CreateAttribute(prefix + key, Sdf.ValueTypeNames.Float).Set(value)
    head.GetPrim().CreateAttribute(prefix + "imageSize", Sdf.ValueTypeNames.Int2).Set(Gf.Vec2i(64, 48))
    head.GetClippingRangeAttr().Set((0.1, 10))
    for samples in (1, 3):
        meta, masks = {}, []
        rgb, depth, _ = render(
            stage,
            str(head.GetPath()),
            Usd.TimeCode.Default(),
            64,
            48,
            device,
            "/Target",
            masks,
            samples,
            meta,
        )
        rows, cols = np.nonzero(masks[0])
        assert len(np.unique(rows)) == len(np.unique(cols)) == 46
        np.testing.assert_array_equal(depth > 0, masks[0] != 0)
        np.testing.assert_array_equal(rgb[..., 0] > 40, masks[0] != 0)
        np.testing.assert_allclose(
            [meta["camera_intrinsics"][k] for k in ("fx", "fy", "cx", "cy")],
            [46.168, 46.168, 31.5, 23.5],
            atol=1e-4,
        )
    print(f"{device}: square-pixel silhouette and aligned RGB/depth/mask passed")
    print(f"{device}: projection, metric depth, color, camera motion passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", default="cuda:0")
    check(parser.parse_args().device)
