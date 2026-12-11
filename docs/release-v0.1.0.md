First Fenrunner content-pack preview.

Two downloads are provided:

- Source assets: editable Blender file, five FBX exports, generation/verification scripts, and machine-readable reports. Blender 4.5 LTS is recommended to inspect the source.
- Windows showcase: extract the whole ZIP and run `Windows/Fenrunner.exe`. Unreal Editor is not required. Windows x64 / DirectX 11 and Microsoft Visual C++ runtime prerequisites are needed.

The pack includes an original 2,400-triangle creature, 22-bone deform rig, UV channel, Idle/Walk/Run/Bite clips, Marsh/Sunset material palettes, Blueprint subclasses, and two configurable ability data assets. Full Unreal project source and generated assets are in the repository.

Controls: WASD/mouse movement and look, Shift run, J/LMB bite, K rush bite, P palette swap, R target/resource reset. Inspect the animation gallery around the training area.

Blender round-trip checks verify weights, UVs, motion, loop closure and horizontal root stability. Unreal checks inspect the actual Blueprint pawn, skeleton and clips, scale, material swapping and configured delayed damage. CI covers the portable asset contract only.

Known limits: FK rig without IK/foot locking, material-color skins without painted textures, hard animation switching, no LOD chain, prototype physics, no networking and no clean-machine compatibility test. Unreal adds an FBX wrapper root and reconstructs the bind pose with warnings. This is an independent AI-assisted Unreal example, not a working Path of Titans mod. Dev Kit integration remains pending approved access.

Each archive has a SHA-256 checksum and build-info file with its source revision. Checksums are integrity checks, not code-signing certificates.
