# Importing and editing Fenrunner

## Source files

Open `SourceAssets/Fenrunner.blend` in Blender. The armature is `Fenrunner_Rig`; `SK_Fenrunner` is one joined, UV-unwrapped mesh with an Armature modifier. The mesh contains separate overlapping islands for the body, head, jaw, limbs, eyes, tail and fins. This is intentional for the small prototype, rather than a production topology claim.

The root bone sits at the origin. The lowest geometry is about 5 cm above it. The Unreal character and gallery apply that offset when placing the mesh against the floor. The source uses centimeters (`unit_settings.scale_length = 0.01`).

The 22 bones include root, pelvis, spine, chest, neck, head, jaw, three tail bones and three bones per leg. It is an FK deform rig, not an animator control rig. All vertex weights are assigned explicitly and checked for normalization.

The four named actions are `A_Fenrunner_Idle`, `A_Fenrunner_Walk`, `A_Fenrunner_Run` and `A_Fenrunner_Bite`. Locomotion clips are in place and include an identical closing pose. There is vertical gait bob but no horizontal root translation. Foot locking and terrain adaptation are unfinished.

## Export settings

`Scripts/build_creature.py` is the reproducible source. It exports the mesh and each clip separately, using selected mesh/armature objects, no generated leaf bones, 24 fps, one-frame samples, no animation simplification, `-Y` forward / `Z` up, and unit conversion. The script writes `Exports/asset-manifest.json` from the generated scene.

The mesh has seven named material regions: Body, Belly, Markings, Fins, Eye, Pupil and Claw. Marsh and Sunset are different colors for those regions. There are no external texture dependencies. One UV channel is included for future painted skins.

## Unreal import

Compile the native module before running `Scripts/import_content.py`; the script needs the `FenrunnerAbility` and `FenrunnerCharacter` classes. It uses `AssetImportTask` and `FbxImportUI`, explicitly disables automatic type detection, imports the skeletal mesh once and assigns that shared skeleton to all animation imports.

The content is under `/Game/Fenrunner`:

- `Meshes`: imported skeletal mesh, skeleton and generated physics asset.
- `Animations`: four animation sequences using the same skeleton.
- `Materials`: master Tint material and fourteen palette instances.
- `Abilities`: two typed data assets.
- `Blueprints`: Marsh and Sunset creature subclasses.
- `Maps`: showcase level; the native game mode creates the gallery and target at runtime.

The FBX armature object is imported as an additional wrapper root, producing 23 imported bones from the 22-bone deform rig. Unreal also logs a relative-matrix bind-pose warning and successfully recreates the bind pose. These are recorded limitations, not suppressed messages. A future interchange pass should aim to eliminate that reconstruction before treating the pack as a general-purpose production asset.

## Change an ability without recompiling

Open `Content/Fenrunner/Abilities/DA_Bite` in Unreal. Its Details panel exposes Damage, Stamina Cost, Cooldown, Reach and Impact Delay. For example, change damage from 24 to 30, save, and hit the training post in Play mode. A fresh 150-health target should then fall to 120 at impact. This example describes the expected edit workflow; it is not claimed as a separate completed playtest.

The native character reads those assets when activating an attack. Runtime guards reject invalid numeric limits. The configured Blueprint can point at another compatible ability asset or swap animation references. The Blueprints currently configure defaults; their event graphs are not authored ability graphs. Actual gameplay behavior is in the small C++ module.

## Path of Titans boundary

Reusable demonstrations here are mesh creation, UVs, weighting, skeletal animation, material regions, FBX interchange, configurable Unreal assets and validation. They are examples of relevant work, not evidence of compatibility with private APIs.

After legitimate Dev Kit access, inspect its supported engine version, creature base classes, skeleton and retarget requirements, animation conventions, ability interfaces, physics setup and publishing tools. Adapt the source against that documentation and test in the actual game. No proprietary field names or interfaces are guessed by this pack. Existing Unreal `.uasset` files may require rebuilding for the Dev Kit's engine version.
