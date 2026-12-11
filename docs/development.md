# From a silhouette to an engine asset

Fenrunner started with a broad head, a long tail and a row of fins so the silhouette would remain recognizable with a small triangle budget. The webbed feet and marsh palette give it a setting without borrowing an existing game's creature design.

The source is a procedural Blender script. Cross-section rings form the body and tail; the jaw and eyes are separate pieces; the legs blend influences across each knee and ankle. There are 2,400 triangles. This approach makes the construction easy to inspect, but leaves overlapping islands and simpler joint deformation than a hand-retopologized model.

## A real animation bug

The first walk and run clips attempted to move the root vertically by assigning its local Z location. The root bone points upward, so its local axes differ from world axes. The result was sideways motion rather than the intended vertical bob.

An independent FBX round-trip check caught horizontal root drift in both locomotion clips. The fix converts a world-space upward displacement into the root bone's local basis. After exporting again, all four clips show pose motion, the three loops close, and the root has no measured horizontal drift. The test reads the exported FBX in fresh Blender scenes; it does not inspect the generating script and assume its intent succeeded.

## A small engine example

The showcase uses the generated Blueprint creature as its playable pawn. C++ handles movement and a short attack state, while typed data assets supply costs, damage, reach, cooldown and impact timing. That makes the asset-editing workflow visible without claiming a Blueprint event-graph implementation.

Palette swapping changes the seven material regions on the same skeletal mesh. Gallery displays show Idle, Walk, Run and Bite simultaneously, so imported clips can be inspected separately from movement input. The native validation checks skeleton references, imported units, palette swapping, configured ability activation and delayed target damage.

The first cooked visual run showed a second problem: assigned palette assets rendered gray. The master material had not enabled Unreal's skeletal-mesh usage flag. The import step now sets that flag, recompiles and saves the master before cooking, and the packaged validation checks that the material supports skeletal rendering. A new visual run confirmed both colors and the bite/rush damage values. Comparing material pointers alone would not have caught the rendering failure.

## Things still worth improving

The gaits need a foot-contact polish pass and a blend space rather than hard clip switches. A control rig, proper skin textures, LODs, physics tuning and networking are unfinished. Unreal currently reconstructs the FBX bind pose during import; a cleaner interchange setup is another useful next task. These limits are part of the project, not hidden behind the showcase renders.

This project was produced with AI assistance, including code-generated geometry and animation. The work is current and its history uses real dates. It should be reviewed as an inspectable learning project, not a claim of previous professional modding experience or private SDK access.
