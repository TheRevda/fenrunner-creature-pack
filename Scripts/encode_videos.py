"""Encode rendered asset frames and an existing game-window recording.

Optional development dependency: imageio-ffmpeg==0.6.0.
Usage: python Scripts/encode_videos.py --gameplay path/to/recording.mkv
The gameplay trim matches the validated 0.2 recording; adjust for another take.
"""
import argparse
from pathlib import Path
import subprocess
import imageio_ffmpeg

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--gameplay',type=Path)
args=parser.parse_args();out=root/'docs/videos';out.mkdir(exist_ok=True)
ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
common=['-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-an','-movflags','+faststart']
subprocess.run([ffmpeg,'-y','-framerate','24','-i',str(root/'Saved/model-video/frame-%04d.png'),*common,str(out/'Fenrunner-ModelReview.mp4')],check=True)
if args.gameplay:
    subprocess.run([ffmpeg,'-y','-ss','1.8','-i',str(args.gameplay),'-t','18.2',*common,str(out/'Fenrunner-Gameplay.mp4')],check=True)
