# Validation — Fenrunner 0.4.0

Checked December 13, 2026 with Blender 4.5.17 LTS and Unreal Engine 5.7.4 on Windows x64.

## Natural locomotion

The walk/run source solves two-bone legs against a flat support plane. Stance feet travel backward at nominal 160 / 360 cm/s movement speeds; swing uses eased travel, lift and toe rotation. Body lowering and counter-rotation run over closed half-second cycles. Bite closes the jaw at its configured 0.25-second impact.

`Exports/gait-contact.json` records 58 stance samples. `Scripts/verify_fbx.py` independently imports the actual FBX exports and measures stance height again in centimeters. Maximum imported height error is below **0.001 cm** for both gaits. Weights, UVs, motion, loop closure and in-place roots pass. These are authored planar contacts, not runtime foot locking on arbitrary terrain. Skin stretching at large joint rotations remains a prototype limitation.

## Different enemy model

Mireclaw is a separate original **25,632-triangle / 19-bone** arthropod with layered shell plates, six jointed legs, articulated pincer tips, eye stalks and mandibles. Fenrunner is a **34,712-triangle / 22-bone** amphibian. They do not share a mesh or skeleton. Mireclaw's Idle, Walk, Attack and Death clips pass independent FBX round-trip checks in `Exports/mireclaw-roundtrip.json`.

Fenrunner adds webbed digits and a continuous ventral vertex-color mask. Imported mesh bounds determine ground alignment. Engagement spacing and attack ranges account for both models' visible heads and pincers.

## Packaged gameplay

**78 native assertions pass, zero failures.** `Exports/unreal-checks.txt` contains each result. New checks inspect the spawned AI controller, distinct cooked mesh/skeleton/clips, sight and obstacle occlusion, steering, target memory, physically moving CharacterMovement, telegraphs, avoided and unavoided strikes, locked attack direction, actual player sweep damage, defeat and reset. Existing resource, ability, gathering and delivery checks still pass.

The C++ state machine includes Patrol, Chase, Investigate, Windup, Recover, Return Home and Dead. Short-range swept steering avoids local obstacles. The movement test advances a real actor through CharacterMovement; state checks also use controlled time steps to isolate transitions. These checks do not establish navigation performance in arbitrary layouts.

## Reviewed media

[Animation review](videos/Fenrunner-AnimationReview.mp4): six seconds of Blender animation, walk first and run second, at 24 fps.

[AI encounter](videos/Fenrunner-AIEncounter.mp4): actual packaged Windows gameplay at 1280×720 / 30 fps. The label identifies automated player inputs. The enemy runs its normal autonomous AI. The demo starts from a normal reset; damage and defeat come from actual combat sweeps. Review checks pursuit, telegraphs, recovery, resource back-off, decreasing health and the defeated state. The silent video contains only the game window. See [video notes](videos/README.md).

## Portable checks and limits

Twelve Python cases cover asset headers, weights/UVs, palettes, durations, imported stance contacts, PBR maps/habitat, the distinct enemy rig/exports and enemy import contracts. CI runs these on Windows and Linux, not Blender or Unreal.

Remaining work: runtime terrain IK, blending into attacks, LODs, networking, expedition persistence, general path planning and clean-machine certification. Local swept steering can fail in concave traps; it is not a navmesh planner. Water is visual dressing. Unreal's wrapper-root and reconstructed FBX bind-pose warnings remain documented. Actual Path of Titans Dev Kit integration is untested.

## Illustrated loadouts and local profile — 0.4

Twenty-six new packaged checks cover slot references, safe-nest rules, no resource refill, loaded Slate materials, all four cooked icon textures, Unreal SaveGame serialization, invalid and future-version profile rejection, preview rollback, blocked menu actions, delayed Crushing Bite damage, timed Guard defense, multiplicative passive stacking, and cooldown enforcement. Earlier enemy, animation, expedition and combat checks still pass.

The portable suite now also validates the catalog against the imported report, source illustration hashes and dimensions, distinct images, and corresponding `.uasset` files. It does not evaluate GPU output or UI click targets.

The packaged game was inspected through its real UI. Clicking Crushing Bite and Marsh Guard changed the selection outline and stats, Ironhide selected correctly, and Slate Rain visibly changed the live creature. Apply equipped both skills and showed their images on the combat HUD. After closing the executable and launching a fresh process, the same two skills, Ironhide and Slate Rain were restored. The actual `FenrunnerLoadoutV1.sav` file was present. Previewing Sunset and canceling restored Slate without applying it. [Restart screenshot](images/loadout-restored.png) records the loaded selections; [picker screenshot](images/nest-adaptations.png) shows the initial selection workflow.

The ability artwork is original AI-generated concept illustration; prompt provenance is included. It is not hand-painted artwork or a model render. Save/load is one local customization profile; expedition progress, multiplayer replication and migration beyond version 1 remain unfinished. Only the existing bite animation is used for both bite attacks.
