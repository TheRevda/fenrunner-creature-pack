# Validation record

December 11, 2026. Local tools: Blender 4.5.17 LTS, Unreal Engine 5.7.4, Windows 11 x64.

## Export round-trip

`Scripts/verify_fbx.py` imports each export into a fresh Blender scene. The mesh preserves 2,400 triangles, its UV channel and normalized weights. All four clips have measurable pose motion; Idle, Walk and Run close their loops, and no clip has measured horizontal root drift after the gait-axis fix. Results are in `Exports/fbx-roundtrip.json`.

## Unreal

The game and editor module compile. The FBX imports produce four sequences sharing one skeleton, with the expected 2.0, 1.0, 0.667 and 0.75-second durations. The imported mesh has seven material slots and centimeter-scale bounds. `Exports/unreal-import.json` records the actual paths and durations.

The opt-in packaged check verifies the Blueprint pawn, assigned mesh, skeleton, animation ownership/duration, scale, ability references, material swapping, activation cost, repeat rejection, delayed training-target damage and reset. A later cooked-material assertion checks skeletal-rendering support rather than assuming assigned materials will render correctly. `Exports/unreal-validation.json` records its result.

The first visual run exposed gray skeletal materials because the master material lacked the skeletal-mesh usage flag. The importer now sets that flag and recompiles/saves the master before cooking. That issue demonstrates why an asset-reference check does not replace a rendered check.

After that fix, all 17 packaged assertions pass, including the cooked skeletal-material capability check. A native-window visual run confirmed both palettes, changing gallery poses, J input and target health dropping from 150 to 126, a later bite to 102, and reset plus K input dropping a fresh target from 150 to 112. Actual window captures are in `docs/images`, distinct from the studio renders. Sustained movement and transition feel have not been exhaustively checked.

Unreal reconstructs the static FBX mesh bind pose during import and logs three related warnings. It also preserves the armature object as a wrapper root, giving 23 imported bones. Those are known interchange limits, not silently suppressed warnings.

## Portable checks

Six standard-library Python tests check distributable FBX headers/files, source presence, manifest weights/UVs, palette coverage and values, imported clip lengths, recorded round-trip results and configured ability limits. GitHub Actions runs these on Windows and Linux. It does not regenerate reports, invoke Blender or compile Unreal.

## Still outside these checks

Production deformation quality, foot-contact polish, animation blending, retargeting, LOD performance, general physics, networking, console/mobile support, a clean-machine Windows run and actual Path of Titans Dev Kit integration remain unverified.
