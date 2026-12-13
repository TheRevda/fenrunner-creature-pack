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

The included scripts generate the geometry and animation. This is an inspectable learning project with current work and real development dates; it does not establish prior professional experience or private SDK access.

## Amphibian redesign and expedition — 0.2

The 2,400-triangle silhouette was replaced with a 34,640-triangle amphibian surface. Smooth cross-sections define the trunk and skull, oriented tubes define muscular limbs, voxel remeshing joins the skin, and inverse-distance transfer restores normalized rig weights. Splayed toes, small teeth, eye ridges and glands add anatomy without relying on stock primitive shapes for the creature body. Original periodic noise produces the PBR maps; no downloaded creature or texture assets are used.

The gameplay now has a complete short objective: scent, gather three distinct caches, return and deliver. Sprinting spends stamina and exhaustion changes movement speed. A stationary territorial hazard telegraphs its strike; evading has a resource cost, cooldown and limited protection. A speed blend space smooths locomotion, while the original bite data assets remain editable.

A guided tour applies movement and actions to the real character. It does not set the objective directly or substitute a prerecorded animation for gameplay. Native checks separately exercise range rejection, duplicate harvest rejection, delivery, health, protection expiry and resource recovery. Production foot contacts, LODs, water movement and navigating enemy behavior still need work.
