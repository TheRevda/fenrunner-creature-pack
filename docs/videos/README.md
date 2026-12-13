# Video evidence

| Clip | Source | Format |
| --- | --- | --- |
| [Model review](Fenrunner-ModelReview.mp4) | Original 0.2 Blender source; a full camera orbit, rendered in Eevee | 10 seconds, 1280×800, 24 fps |
| [Gameplay](Fenrunner-Gameplay.mp4) | Actual 0.2 Windows executable captured with OBS window capture | 18.2 seconds, 1280×720, 30 fps |

Both files are silent H.264 MP4s. The gameplay source is only the Fenrunner window, with no desktop or microphone source. The recording shows the on-screen **Guided Demo / automated inputs, real gameplay systems** label. The tour moves the actual character, activates scent and evade, gathers each cache through the normal interaction method, and returns to the nest.

The original recording was 35 seconds. Only its initial 1.8 seconds of launch/black frames and redundant idle time after completion were removed; playback speed is unchanged. In the published clip, the first cache is collected around 4 seconds, the second around 7 seconds, the return objective appears around 11 seconds, and expedition completion is visible around 14 seconds. The model turntable is an asset render, not gameplay.

`Scripts/render_video.py` generates the 240 model-review frames. `Scripts/encode_videos.py` encodes those frames and an existing OBS gameplay recording. OBS and FFmpeg are development tools and are not required to run the game.

## 0.3 animation and enemy videos

- [Animation review](Fenrunner-AnimationReview.mp4): 6 seconds, 1280×800, 24 fps, rendered in Blender from the current source. Walk occupies the first three seconds; run occupies the next three.
- [AI encounter](Fenrunner-AIEncounter.mp4): 46.2 seconds, 1280×720, 30 fps, recorded from the actual 0.3 Windows build. The autonomous enemy patrols/pursues, telegraphs attacks, recovers, takes player damage and reaches its defeated state. Automated player inputs are explicitly labeled; the demo uses ordinary movement, evades, stamina regeneration and bite sweeps.

The encounter recording was 50 seconds. Only the initial 1.8 seconds of launch/black frames and redundant post-defeat idle were removed. No speed changes or fabricated combat outcomes were added. `Scripts/render_animation_review.py` reproduces the authored animation review; both videos are silent.
