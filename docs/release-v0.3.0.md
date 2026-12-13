Fenrunner 0.3.0 — Mireclaw encounter and grounded locomotion

Fenrunner now has baked stance/swing leg placement, toe lift, counter-rotation and lower sprint posture. Walking and running both loop at 0.5 seconds; movement speeds are matched to 160 / 360 cm/s. Exported stance-foot heights are independently checked after FBX import. Bite timing now closes the jaw at its configured impact, and Mireclaw's attack follows through after contact.

The player model adds webbed digits, softer ventral coloration and ground alignment from the imported mesh bounds. It has 34,712 triangles. Mireclaw is a separate original 25,632-triangle, 19-bone arthropod with layered armor, six legs, two pincers, mandibles, and its own idle/scuttle/attack/death animation set.

Mireclaw patrols, detects through a sight cone and line of sight, pursues, searches the last seen position, returns to its territory, and commits to telegraphed directional attacks. Player bites damage it; defeat halts its AI, releases collision and plays its death animation. Reset restores it. The practice snag remains a training target and no longer attacks.

The Windows ZIP runs without Unreal Editor. Extract all files and start Windows/Fenrunner.exe. Windows x64 / DirectX 11 and Visual C++ runtime prerequisites apply. The source pack includes both editable Blender files, animation generation and export checks, Unreal assets and C++ AI.

Controls: WASD move, Tab cursor/mouse look, Shift sprint, J/LMB bite, K rush bite, Space evade, Q scent, E gather/deliver, P palette, R reset. Guided Tour demonstrates the expedition. AI Encounter demonstrates automated player inputs against the real autonomous enemy; it starts from a normal reset and resolves damage through actual combat.

Validation: 52 packaged Unreal assertions and 10 portable asset checks pass. Both rigs pass independent FBX round-trip checks. New video evidence includes the authored walk/run review and recorded enemy encounter.

Limits: baked planar foot placement rather than runtime terrain IK; local swept steering rather than general navmesh path planning; no LOD chain, networking or persistence. Imported FBX wrapper-root/bind-pose limitations remain documented. Actual Path of Titans Dev Kit integration is still untested.
