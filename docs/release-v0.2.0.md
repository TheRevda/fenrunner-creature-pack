Fenrunner 0.2.0 — Marsh Provisions

The creature has been rebuilt as an amphibian predator: a connected muscular trunk and limbs, splayed digits, broad skull, articulated jaw, small teeth, skin glands and original 2048px albedo/normal/roughness maps. The source has 18,062 vertices and 34,640 triangles. Both material palettes now use the textured skin in the actual Unreal build.

The playable preview adds a short expedition. Use scent to locate three food caches, gather each once, and deliver them to the nest. Sprinting drains stamina; exhaustion slows movement until recovery. Space evades a telegraphed territorial strike with a brief protection window. Idle/walk/run are driven by a shared speed blend space.

Extract the entire Windows ZIP and run Windows/Fenrunner.exe. Windows x64 / DirectX 11 and the Microsoft Visual C++ runtime are required. Unreal Editor is not required.

Controls: WASD move, Tab toggle cursor/mouse look, Shift sprint, J/LMB bite, K rush bite, Q scent, E gather/deliver, Space evade, P palette, R reset. The Guided Tour button runs automated movement through the actual gameplay systems.

The source pack includes editable Blender files, PBR maps, FBX exports, original habitat meshes, Unreal content, generation scripts and validation reports. Thirty-five packaged engine assertions pass; Blender round-trip checks verify exported geometry, UVs, weights, animation motion, loop closure and in-place roots. Portable tests run separately in CI.

Known limits: FK rig without foot locking or terrain IK, no LOD chain, prototype collision and water, no networking or save system, and no clean-machine test. The territorial hazard is attached to a snag; it is not an enemy with navigation AI. Unreal retains an FBX wrapper root and reconstructs its bind pose during import. This is independent Unreal content, not a Path of Titans Dev Kit mod.

The model-review video is a Blender render. Gameplay footage is recorded from the packaged build with automated demo inputs clearly labeled on screen. Neither video contains microphone audio.
