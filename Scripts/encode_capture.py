"""Encode existing CUA-captured game-window PNGs. Optional dependency: Pillow."""
import json
from pathlib import Path
from PIL import Image

root=Path(__file__).resolve().parents[1]
capture=root/'Saved'/'capture'
paths=sorted(capture.glob('frame-*.png'))
times=json.loads((capture/'times.json').read_text())
if len(paths)!=len(times) or not paths: raise ValueError('Missing capture frames or timings')
durations=[max(10,round((b-a)/10)*10) for a,b in zip(times,times[1:])]
durations.append(durations[-1] if durations else 500)
frames=[Image.open(path).convert('RGB') for path in paths]
frames[0].save(root/'docs'/'images'/'unreal-showcase.gif',save_all=True,append_images=frames[1:],duration=durations,loop=0)
print(f'Encoded {len(frames)} actual game-window frames, {sum(durations)/1000:.2f} seconds')
