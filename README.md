# Fenrunner Creature Pack

[![Asset contract](https://github.com/TheRevda/fenrunner-creature-pack/actions/workflows/assets.yml/badge.svg)](https://github.com/TheRevda/fenrunner-creature-pack/actions/workflows/assets.yml)

An original stylized marsh creature, taken from a procedural Blender model through rigging, animation, FBX export and an interactive Unreal showcase.

![Original Fenrunner, marsh palette, rendered from the editable Blender source](docs/images/fenrunner-marsh.png)

**[Download the Windows showcase and source asset pack](https://github.com/TheRevda/fenrunner-creature-pack/releases/tag/v0.1.0)** · [Import and editing guide](docs/workflow.md) · [Design and development notes](docs/development.md)

The source includes the editable `.blend`, generating scripts, UVs, skin weights, four animation clips, two material palettes, Unreal assets, actual Blueprint subclasses and typed ability data assets. The project is; the files and validation results are included so its behavior can be inspected.

This is an independent Unreal content pack demonstrating workflows relevant to creature modding. ** and has not been tested in its Dev Kit.** Integration with that SDK remains pending approved access. 

## Marsh walk demo

[Watch the rendered marsh walk (MP4)](https://raw.githubusercontent.com/TheRevda/fenrunner-creature-pack/main/docs/images/marsh-walk.mp4) · [Render script](Scripts/marsh_study.py)

![Fenrunner walking through the sedge banks](docs/images/marsh-walk.jpg)

A three-second Blender lighting and material study using the original walk cycle. The creature has a subdivided silhouette, mottled hide and fine scale relief. Procedural sedges and peat water frame the crossing. The downloadable Unreal build uses the earlier materials.

To reproduce, generate the source blend as described below, then run `blender -b SourceAssets/Fenrunner.blend -P Scripts/marsh_study.py` from the project root. Encode the resulting frames with `ffmpeg -framerate 12 -i MarshDemoFrames/%03d.png -c:v libx264 -pix_fmt yuv420p marsh-walk.mp4`.

## What's included

| Asset | Details |
| --- | --- |
| Mesh | 1,264 source vertices, 2,400 triangles, one UV channel, seven material regions |
| Rig | 22 FK deform bones; Unreal imports an additional FBX armature wrapper root |
| Idle | 2-second loop |
| Walk | 1-second in-place loop |
| Run | 0.667-second in-place loop |
| Bite | 0.75-second attack clip |
| Skins | Marsh and Sunset material palettes; shared mesh, skeleton and UVs |
| Blueprints | `BP_Fenrunner` and `BP_Fenrunner_Sunset`, with editable mesh, clips, palettes and ability references |
| Ability assets | `DA_Bite` and `DA_Dash`, with damage, cost, cooldown, reach and impact delay |
| Showcase | Controllable creature, animation gallery and a training post with health |

The palettes use material colors rather than painted textures. The source UVs leave room for a later texture pass.

![Sunset palette, rendered from the same source mesh](docs/images/fenrunner-sunset.png)

## Try the showcase

Extract the complete Windows ZIP and run `Windows/Fenrunner.exe`. Keep all accompanying folders together. Unreal Editor is not required; a fresh Windows machine may need the Microsoft Visual C++ runtime. The preview targets Windows x64 / DirectX 11.

| Input | Action |
| --- | --- |
| WASD / mouse | Move / look |
| Shift | Run and switch to the run clip |
| J or left mouse | Reed Bite: 15 stamina, 24 damage, 1-second cooldown |
| K | Rush Bite: 28 stamina, 38 damage, 4-second cooldown |
| P | Swap Marsh / Sunset palette |
| R | Reset stamina, cooldowns and training-post health |

The gallery loops all four clips on separate displays. Attacks play the bite clip and resolve a forward collision sweep after the configured impact delay. Rush Bite adds movement; it is a simple showcase ability, not an implementation of a proprietary game ability system.

![Actual packaged Unreal showcase: animated gallery, bite damage and palette changes](docs/images/unreal-showcase.gif)

This is a low-frame-rate capture of the running Windows build, with capture timing preserved. It is separate from the Blender studio renders above. Keyboard bites, 24/38 damage on the training post, reset, and visible palette swapping were checked in this build.

## Rebuild the assets

Blender 4.5.17 LTS was used. From this repository, replace `blender` with its executable path if needed:

```console
blender --background --factory-startup --python-exit-code 1 --python Scripts/build_creature.py
blender --background --factory-startup --python-exit-code 1 --python Scripts/verify_fbx.py
blender --background --factory-startup --python-exit-code 1 --python Scripts/render_creature.py
```

The first command rewrites the generated `.blend` and FBX exports. The second imports the FBX files into fresh scenes and checks geometry, UVs, weights, actual pose motion, loop closure and horizontal root drift. The third renders the source mesh for documentation; studio renders are not gameplay screenshots.

With Unreal Engine 5.7 and its C++ build prerequisites installed:

```powershell
./Scripts/build.ps1 -Task Editor
./Scripts/build.ps1 -Task Content
./Scripts/build.ps1 -Task Package
./Scripts/build.ps1 -Task Validate
```

Pass `-EngineRoot` for another engine location. The content step imports FBX using Unreal's legacy importer, builds material instances, creates ability assets and Blueprint defaults, and saves the showcase map. Generated Unreal assets are included for inspection.

## Checks and limits

```console
python -m unittest discover -s Tests -v
```

CI checks the portable asset contract on Windows and Linux. Blender round-trip and Unreal import/package checks are local workflows; CI does not run either application. All 17 packaged assertions pass. Machine-readable results and the filtered Unreal check log live in `Exports`. See [the validation record](docs/validation.md).

This is a low-poly prototype rig, with no IK, foot locking, retarget setup, authored animation Blueprint, texture painting, LOD chain, networking or platform certification. Movement currently switches single animation clips rather than blending them. Mesh parts form overlapping islands rather than a single watertight sculpt.

Unreal reconstructs the FBX mesh bind pose during import and reports three related warnings. The imported skeleton, animation ownership, material slots and scale are checked afterward; that does not prove the asset will import without adjustments into another engine or Dev Kit. See [the workflow notes](docs/workflow.md) for the exact current scope.
