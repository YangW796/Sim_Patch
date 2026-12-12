"""Preserve the native bottle collider and attach it to the single task-managed body."""


def bind_container_colliders():
    from pxr import Usd, UsdGeom, UsdPhysics

    from env.scene_manager.objects import rigid

    reference = rigid.add_reference_to_stage

    def attach(usd_path, prim_path):
        root = reference(usd_path=usd_path, prim_path=prim_path)
        if str(prim_path).split("/")[-2] not in ("wine_bottle", "wuliangye"):
            return root
        for child in Usd.PrimRange(root):
            if (
                child != root
                and child.HasAPI(UsdPhysics.RigidBodyAPI)
                and not UsdGeom.Xformable(child).GetResetXformStack()
            ):
                child.RemoveAPI(UsdPhysics.RigidBodyAPI)
        return root

    rigid.add_reference_to_stage = attach
