import sys

from pxr import Gf, Sdf, Usd, UsdShade

source = Sdf.Layer.FindOrOpen(sys.argv[1])
copy = Sdf.Layer.CreateNew(sys.argv[2])
copy.TransferContent(source)
stage = Usd.Stage.Open(copy)
materials = []
for prim in stage.Traverse():
    attr = prim.GetAttribute("info:mdl:sourceAsset")
    asset = attr.Get() if attr else None
    if not asset or not asset.path.startswith("https://"):
        continue
    material = prim.GetParent()

    prim.RemoveProperty("info:mdl:sourceAsset")
    materials.append((material, asset.path))
assert len(materials) == 3
for prim, asset in materials:
    material = UsdShade.Material(prim)
    prim.RemoveProperty("outputs:mdl:surface")
    shader = UsdShade.Shader.Define(stage, prim.GetPath().AppendChild("OfflinePreview"))
    shader.CreateIdAttr("UsdPreviewSurface")
    plastic = "Plastic" in asset
    shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(
        Gf.Vec3f(*(0.12, 0.12, 0.12) if plastic else (0.42, 0.42, 0.42))
    )
    shader.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(0.0 if plastic else 0.7)
    shader.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(0.45)
    material.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(), "surface")
assert "https://" not in copy.ExportToString()
copy.Save()
