"""Keep the instance layout and apply the physically initialized robot link poses."""

from pathlib import Path
import os

import numpy as np
from pxr import Usd, UsdGeom, UsdPhysics


def pose_scene(composed, stepped, output, camera):
    composed, stepped, output = map(lambda p: Path(p).resolve(), (composed, stepped, output))
    previous = Usd.Stage.Open(str(composed))
    snapshot = Usd.Stage.Open(str(stepped))
    layer = Usd.Stage.CreateInMemory()
    layer.GetRootLayer().subLayerPaths = [str(composed)]
    UsdGeom.SetStageMetersPerUnit(layer, UsdGeom.GetStageMetersPerUnit(previous))
    UsdGeom.SetStageUpAxis(layer, UsdGeom.GetStageUpAxis(previous))
    prim = snapshot.GetPrimAtPath("/" + camera.split("/")[1])
    ref = UsdGeom.XformCache()
    original = np.array(ref.GetLocalToWorldTransform(previous.GetPrimAtPath(camera)))
    target = np.array(ref.GetLocalToWorldTransform(snapshot.GetPrimAtPath(camera)))
    changed = 0
    for link in Usd.PrimRange(prim):
        if not link.HasAPI(UsdPhysics.RigidBodyAPI) and link != prim:
            continue
        src = UsdGeom.Xformable(link)
        dst = UsdGeom.Xformable(layer.GetPrimAtPath(link.GetPath()))
        local = src.GetLocalTransformation()
        if (
            np.allclose(np.array(local), np.array(dst.GetLocalTransformation()), atol=1e-9, rtol=0)
            and src.GetResetXformStack() == dst.GetResetXformStack()
        ):
            continue
        dst.MakeMatrixXform().Set(local)
        dst.SetResetXformStack(src.GetResetXformStack())
        changed += 1
    current = np.array(UsdGeom.XformCache().GetLocalToWorldTransform(layer.GetPrimAtPath(camera)))
    np.testing.assert_allclose(current, target, atol=2e-6, rtol=0)
    root = layer.GetRootLayer()
    root.Export(str(output))
    from pxr import Sdf

    stored = Sdf.Layer.FindOrOpen(str(output))
    stored.subLayerPaths = [os.path.relpath(composed, output.parent)]
    stored.Save()
    a, b = original[2, :3], target[2, :3]
    angle = np.rad2deg(np.arccos(np.clip(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)), -1, 1)))
    return dict(
        link_transforms_updated=changed,
        camera=camera,
        optical_axis_change_degrees=float(angle),
        camera_displacement_m=float(
            np.linalg.norm(original[3, :3] - target[3, :3]) * UsdGeom.GetStageMetersPerUnit(previous)
        ),
        camera_world=target.tolist(),
        source="stepped robot links with original instance objects",
    )
