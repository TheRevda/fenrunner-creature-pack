# Fenrunner Creature Pack

[![Asset contract](https://github.com/TheRevda/fenrunner-creature-pack/actions/workflows/assets.yml/badge.svg)](https://github.com/TheRevda/fenrunner-creature-pack/actions/workflows/assets.yml)

An original amphibian predator with editable Blender anatomy, textured skin, skeletal animation and a playable Unreal marsh expedition.

![Original Fenrunner, marsh palette, rendered from the editable Blender source](docs/images/fenrunner-marsh.png)

**[Download the Windows showcase and source asset pack](https://github.com/TheRevda/fenrunner-creature-pack/releases/tag/v0.4.0)** Â· [Import and editing guide](docs/workflow.md) Â· [Design and development notes](docs/development.md)

The source includes the editable `.blend`, generating scripts, UVs, skin weights, four animation clips, three material palettes, Unreal assets, actual Blueprint subclasses and typed ability data assets.
This independent Unreal content pack demonstrates creature-modding workflows. Integration with the Path of Titans Dev Kit remains pending approved access and has not been tested.

## Nest adaptations — 0.4

![Actual packaged Nest Adaptations screen with illustrated skill selection and Slate Rain preview](docs/images/nest-adaptations.png)

Press **C** at the nest to choose a bite, utility skill, passive trait and cosmetic skin. Four original, AI-generated amphibian illustrations identify the skills; selection shows damage, cost, cooldown and a short description. Selected skills also appear on the combat HUD. Preview Marsh Reed, Sunset Ochre or Slate Rain on the live creature and orbit with A/D. **Apply & Save** remembers your choices between sessions; Cancel restores the equipped skin.

Reed Bite trades speed for damage against Crushing Bite. Rush Bite offers a lunge; Marsh Guard instead reduces incoming damage for four seconds. Trailrunner favors stamina recovery, while Ironhide adds defense at a higher sprint cost. Changes require safety at the nest, clear cooldowns and a stationary creature; they do not heal, refill stamina or pause combat.

[Customization and balance details](docs/customization.md) · [Illustration sources, credits and exact prompts](SourceAssets/UI/README.md)

## Videos

[New walk/run animation review](docs/videos/Fenrunner-AnimationReview.mp4) · [AI encounter recording](docs/videos/Fenrunner-AIEncounter.mp4)

The earlier [0.2 model turntable](docs/videos/Fenrunner-ModelReview.mp4) and [0.2 expedition recording](docs/videos/Fenrunner-Gameplay.mp4) are retained as historical comparisons.

The walk/run review is a Blender render. The AI encounter is recorded from the packaged Windows build; its label distinguishes automated player inputs from the autonomous enemy AI.

## Earlier marsh walk study

[Watch the rendered marsh walk (MP4)](https://raw.githubusercontent.com/TheRevda/fenrunner-creature-pack/main/docs/images/marsh-walk.mp4) Â· [Render script](Scripts/marsh_study.py)

![Fenrunner walking through the sedge banks](docs/images/marsh-walk.jpg)

A three-second Blender lighting and material study using the original walk cycle. The creature has a subdivided silhouette, mottled hide and fine scale relief. Procedural sedges and peat water frame the crossing. This older study predates the 0.2 amphibian redesign; the current Windows download uses the new PBR skin and geometry.

To reproduce, generate the source blend as described below, then run `blender -b SourceAssets/Fenrunner.blend -P Scripts/marsh_study.py` from the project root. Encode the resulting frames with `ffmpeg -framerate 12 -i MarshDemoFrames/%03d.png -c:v libx264 -pix_fmt yuv420p marsh-walk.mp4`.

## What's included

| Asset | Details |
| --- | --- |
| Mesh | 18,126 source vertices, 34,712 triangles, one UV channel, seven material regions |
| Rig | 22 FK deform bones; Unreal imports an additional FBX armature wrapper root |
| Idle | 2-second loop |
| Walk | 0.5-second in-place loop; planted stance and eased swing |
| Run | 0.5-second in-place loop; lower stance, weight shift and toe lift |
| Bite | 0.75-second attack clip |
| Skins | Marsh Reed, Sunset Ochre and Slate Rain; live preview on the shared mesh |
| Blueprints | `BP_Fenrunner` and `BP_Fenrunner_Sunset`, with editable mesh, clips, palettes and ability references |
| Ability assets | Four typed assets: Reed Bite, Crushing Bite, Rush Bite and Marsh Guard; two selectable active slots |
| Expedition | Three caches, scent tracking, one-time gathering, nest delivery, health, evade and exhaustion |
| Locomotion | Speed-driven idle/walk/run blend space |
| Enemy | Mireclaw: original 25,632-triangle arthropod, 19-bone rig and four clips |
| Habitat | Five original Blender meshes: terrain, reeds, rock, snag and water sheet |

The palettes use original **2048 × 2048 albedo, tangent normal and roughness maps**, plus a smooth vertex-painted ventral mask and webbed digits. The skin has mottling, pores, varied roughness and damp highlights. The trunk, tail, skull and limbs share a remeshed organic surface; the jaw, eyes, teeth, glands and digits are separate deforming details.

![Sunset palette, rendered from the same source mesh](docs/images/fenrunner-sunset.png)

## Mireclaw

![Original Mireclaw enemy rendered from its separate Blender source](docs/images/mireclaw.png)

Mireclaw has its own six-legged silhouette, overlapping shell plates, jointed limbs, articulated pincer tips, eyes and mandibles. Its **19-bone skeleton is separate from Fenrunner's**, with Idle, Scuttle, Attack and Death clips. The C++ enemy uses CharacterMovement and swept local obstacle steering; it does not depend on a navmesh or a prerecorded patrol animation. It has sight-cone and obstruction checks, short-term target memory, a territory leash, a locked attack direction and an explicit recovery window. Local steering can still get trapped in complicated concave layouts.

## Try the showcase

Extract the complete Windows ZIP and run `Windows/Fenrunner.exe`. Keep all accompanying folders together. Unreal Editor is not required; a fresh Windows machine may need the Microsoft Visual C++ runtime. The preview targets Windows x64 / DirectX 11.

| Input | Action |
| --- | --- |
| WASD / Tab / mouse | Move; Tab toggles cursor and mouse look |
| Shift | Sprint; sustained movement drains stamina and can cause exhaustion |
| J / left mouse in mouse-look mode | Equipped bite: Reed Bite or Crushing Bite |
| K | Equipped utility: Rush Bite or Marsh Guard |
| C | Open Nest Adaptations while safe and stationary at the nest |
| P | Cycle cosmetic skins at the safe nest |
| Q | Scent pulse reveals uncollected caches for eight seconds |
| E | Gather a nearby cache or deliver all three at the nest |
| Space | Evade; costs stamina and grants 0.4 seconds of protection |
| R | Reset expedition, health, stamina, caches and target |
| Guided Tour button | Run an automated expedition |
| AI Encounter button | Watch automated player inputs against the autonomous enemy |

Collect three food caches and bring them back to the pale nest ring. Mireclaw patrols the marsh, detects visible nearby movement, pursues, searches the last seen location and returns to its territory. It commits to a pincer strike after an amber warning: leave its reach or evade before impact, then counterattack during recovery. Bites and rush bites damage it; defeat stops its AI and plays a collapse animation. The nest is a safe area. The gallery still loops all four clips on separate displays. Attacks play the bite clip and resolve a forward collision sweep after the configured impact delay. Rush Bite adds movement; it is a simple showcase ability, not an implementation of a proprietary game ability system.

![Earlier 0.1 packaged showcase, before the amphibian redesign](docs/images/unreal-showcase.gif)

This is a low-frame-rate capture of the running Windows build, with capture timing preserved. It is separate from the Blender studio renders above. Keyboard bites, 24/38 damage on the training post, reset, and visible palette swapping were checked in this build.

## Rebuild the assets

Blender 4.5.17 LTS was used. From this repository, replace `blender` with its executable path if needed:

```console
blender --background --factory-startup --python-exit-code 1 --python Scripts/build_creature.py
blender --background --factory-startup --python-exit-code 1 --python Scripts/build_habitat.py
blender --background --factory-startup --python-exit-code 1 --python Scripts/build_mireclaw.py
blender --background --factory-startup --python-exit-code 1 --python Scripts/verify_mireclaw.py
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

CI checks the portable asset contract on Windows and Linux. Blender round-trip and Unreal import/package checks are local workflows; CI does not run either application. All 78 packaged assertions pass, including scent, evade, health, sprint exhaustion, unique gathering, delivery, reset and real enemy perception/movement/combat. Machine-readable results and the filtered Unreal check log live in `Exports`. See [the validation record](docs/validation.md).

The model is a detailed procedural prototype. Locomotion uses baked two-bone leg placement on a flat plane; runtime terrain IK, production retopology, LODs, networking, expedition persistence and platform certification remain unfinished. Idle/walk/run blend by speed; bite is a separate sequence. The organic body is connected, while anatomical details remain separate mesh islands. Water is visual dressing over simple collision, not a swimming system.

Unreal reconstructs the FBX mesh bind pose during import and reports three related warnings. The imported skeleton, animation ownership, material slots and scale are checked afterward; that does not prove the asset will import without adjustments into another engine or Dev Kit. See [the workflow notes](docs/workflow.md) for the exact current scope.
