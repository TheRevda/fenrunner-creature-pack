"""Run in UnrealEditor-Cmd; update loadouts without reimporting the meshes."""

import json
from pathlib import Path
import unreal

root = Path(__file__).resolve().parents[1]
tools = unreal.AssetToolsHelpers.get_asset_tools()


def load(path):
    return unreal.EditorAssetLibrary.load_asset(path)


catalog = json.loads((root / "Config/creature-customization.json").read_text())
ability_class = unreal.load_class(None, "/Script/Fenrunner.FenrunnerAbility")
abilities = {}
icon_names = {
    "Bite": "ReedBite",
    "Crush": "CrushingBite",
    "Dash": "RushBite",
    "Guard": "MarshGuard",
}
icons = {}
for ability, icon_name in icon_names.items():
    task = unreal.AssetImportTask()
    task.set_editor_property("factory", unreal.TextureFactory())
    texture_name = "T_Ability_" + icon_name
    for key, value in {
        "filename": str(root / "SourceAssets/UI" / (texture_name + ".png")),
        "destination_path": "/Game/Fenrunner/UI",
        "destination_name": texture_name,
        "automated": True,
        "save": True,
        "replace_existing": True,
    }.items():
        task.set_editor_property(key, value)
    tools.import_asset_tasks([task])
    texture = load("/Game/Fenrunner/UI/" + texture_name)
    texture.set_editor_property(
        "mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS
    )
    texture.set_editor_property(
        "compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON
    )
    texture.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    texture.set_editor_property("srgb", True)
    unreal.EditorAssetLibrary.save_loaded_asset(texture, only_if_is_dirty=False)
    icons[ability] = texture
for name, definition in catalog["abilities"].items():
    path = "/Game/Fenrunner/Abilities/DA_" + name
    asset = load(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if asset is None:
        factory = unreal.DataAssetFactory()
        factory.set_editor_property("data_asset_class", ability_class)
        asset = tools.create_asset(
            "DA_" + name, "/Game/Fenrunner/Abilities", ability_class, factory
        )
    for key, value in definition.items():
        asset.set_editor_property(key, value)
    asset.set_editor_property("icon", icons[name])
    unreal.EditorAssetLibrary.save_loaded_asset(asset, only_if_is_dirty=False)
    abilities[name] = asset
# Slate reuses original PBR maps and vertex-painted ventral mask.
colors = [
    (0.18, 0.30, 0.38, 1),
    (0.49, 0.57, 0.59, 1),
    (0.075, 0.13, 0.18, 1),
    (0.25, 0.38, 0.43, 1),
    (0.88, 0.62, 0.20, 1),
    (0.012, 0.016, 0.02, 1),
    (0.2, 0.24, 0.25, 1),
]
slots = ["Body", "Belly", "Markings", "Fins", "Eye", "Pupil", "Claw"]
for slot, color in zip(slots, colors):
    name = "MI_Slate_" + slot
    path = "/Game/Fenrunner/Materials/" + name
    material = load(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if material is None:
        material = tools.create_asset(
            name,
            "/Game/Fenrunner/Materials",
            unreal.MaterialInstanceConstant,
            unreal.MaterialInstanceConstantFactoryNew(),
        )
    parent = load(
        "/Game/Fenrunner/Materials/"
        + ("M_FenrunnerTint" if slot in ("Eye", "Pupil", "Claw") else "M_AmphibianSkin")
    )
    unreal.MaterialEditingLibrary.set_material_instance_parent(material, parent)
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(
        material, "Tint", unreal.LinearColor(*color)
    )
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(
        material, "VentralTint", unreal.LinearColor(*colors[1])
    )
    unreal.EditorAssetLibrary.save_loaded_asset(material, only_if_is_dirty=False)
for name in ["BP_Fenrunner", "BP_Fenrunner_Sunset"]:
    blueprint = load("/Game/Fenrunner/Blueprints/" + name)
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    default = unreal.get_default_object(blueprint.generated_class())
    default.set_editor_property(
        "bite_choices", [abilities[k] for k in catalog["slots"]["bite"]]
    )
    default.set_editor_property(
        "utility_choices", [abilities[k] for k in catalog["slots"]["utility"]]
    )
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    unreal.EditorAssetLibrary.save_loaded_asset(blueprint, only_if_is_dirty=False)
report = json.loads((root / "Exports/unreal-import.json").read_text())
report["abilities"] = catalog["abilities"]
report["customization"] = catalog
(root / "Exports/unreal-import.json").write_text(json.dumps(report, indent=2) + "\n")
unreal.log("FENRUNNER_CUSTOMIZATION_READY")
