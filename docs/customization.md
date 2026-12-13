# Nest adaptations — Fenrunner 0.4

Press **C** at the nest, or click **Loadout** with the cursor visible. Stop moving and wait until every ability, evade and scent cooldown has expired. The creature must be alive, and Mireclaw must be at least 6.5 m away. Guided demonstrations must be stopped with R first.

Choose one illustrated skill in each active slot and one passive trait. The selected skill shows its cost, cooldown and description beside the images. Click a skin to preview it on the actual creature; A/D orbits the camera. **Apply & Save** equips the choices and writes a local profile. **Cancel**, C or Escape restores the equipped skin. The menu does not pause combat, heal the creature, refill stamina, or clear cooldowns. Moving out of safety closes it automatically.

| Slot | Choice | Tradeoff |
| --- | --- | --- |
| J / bite | Reed Bite | 24 damage, 15 stamina, 1 s cooldown, 0.25 s impact |
| J / bite | Crushing Bite | 44 damage, 25 stamina, 2.8 s cooldown, 0.48 s impact |
| K / utility | Rush Bite | Forward lunge, 38 damage, 28 stamina, 4 s cooldown |
| K / utility | Marsh Guard | No attack; 40% damage reduction for 4 s, 25 stamina, 12 s cooldown |
| Passive | Trailrunner | 20 stamina/s recovery after the recovery delay; sprint costs 19/s |
| Passive | Ironhide | 15% damage reduction; recovery 16/s, sprint cost 22/s |

Guard and Ironhide multiply: a 20-damage strike becomes `20 × 0.6 × 0.85 = 10.2`. Evade still prevents damage during its short protection window. Guard has a teal ground ring and a HUD indicator while active. Both bite choices currently share the existing jaw animation; Crushing Bite uses a later impact and longer cooldown, not a newly authored clip.

**Marsh Reed**, **Sunset Ochre** and **Slate Rain** use the same original mesh, rig, UVs, PBR textures and seven material regions. Slate adds blue-gray hide and gold eyes. Skins have no combat modifiers, prices or unlock requirements.

## Local profile

The version-1 Unreal SaveGame stores only the two ability indices, passive index and skin index. `FenrunnerLoadoutV1.sav` lives in the game's `Saved/SaveGames` directory. Expedition reset retains this loadout; a fresh session starts with the saved selections and fresh encounter resources. This is one local profile, not cloud storage or a saved expedition.

All fields are validated before any selection changes. An unreadable profile, unsupported version or out-of-range choice falls back to the Blueprint defaults. A failed save leaves the equipped build usable and reports that it could not be saved. Validation mode neither reads nor writes the player's slot.

## Authoring

`Config/creature-customization.json` defines the catalog used by `Scripts/import_customization.py`. The script creates real typed `DA_Bite`, `DA_Crush`, `DA_Dash` and `DA_Guard` assets, assigns the two choice arrays on the creature Blueprints, and creates the Slate material instances. Running the complete content importer also runs this step. For an incremental update, compile the Editor target and run:

```powershell
& "$EngineRoot/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" ./Fenrunner.uproject -run=pythonscript "-script=$PWD/Scripts/import_customization.py" -unattended -nullrhi
```

Damage, cost and cooldown shown on the cards are read from the loaded ability assets. Passive coefficients, the Guard reduction and the two-slot UI layout are currently native C++ rules; changing their catalog descriptions alone does not change gameplay. The four choices are curated rather than an arbitrary-size ability inventory.

This is an original standalone Unreal loadout implementation. Path of Titans Dev Kit integration, replication and multiplayer authority remain untested.

## Illustration provenance

The four images were created with the built-in OpenAI image-generation tool from original amphibian-and-reed prompts, without reference artwork. They are conceptual illustrations rather than renders of the playable model. [Source images and exact prompts](../SourceAssets/UI/README.md) are included; no Alderon artwork or interface assets are used.
