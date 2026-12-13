"""Encode 0.3 media. Optional dependency: imageio-ffmpeg==0.6.0.

python Scripts/encode_encounter.py --animation
python Scripts/encode_encounter.py --recording take.mkv --start 1.8 --duration 44
Only trims are applied to gameplay; playback speed is unchanged and audio removed.
"""
from pathlib import Path
import argparse,subprocess
import imageio_ffmpeg
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--animation',action='store_true');p.add_argument('--recording',type=Path);p.add_argument('--start',type=float,default=0);p.add_argument('--duration',type=float)
a=p.parse_args();ffmpeg=imageio_ffmpeg.get_ffmpeg_exe();out=root/'docs/videos';out.mkdir(exist_ok=True)
options=['-c:v','libx264','-preset','fast','-crf','19','-an','-pix_fmt','yuv420p','-movflags','+faststart']
if a.animation:
    subprocess.run([ffmpeg,'-y','-framerate','24','-i',str(root/'Saved/animation-video/frame-%04d.png'),*options,str(out/'Fenrunner-AnimationReview.mp4')],check=True)
if a.recording:
    trim=['-t',str(a.duration)] if a.duration else []
    subprocess.run([ffmpeg,'-y','-ss',str(a.start),'-i',str(a.recording),*trim,*options,str(out/'Fenrunner-AIEncounter.mp4')],check=True)
