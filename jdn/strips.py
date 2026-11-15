"""Timecoded 8x5 frame strip per clip (or given files): SCRATCH/strips/<name>.jpg"""
import os, sys, glob, subprocess, tempfile
from PIL import Image, ImageDraw
S = open("jdn/.scratch").read().strip(); os.makedirs(f"{S}/strips", exist_ok=True)
files = sys.argv[1:] or sorted(glob.glob(f"{S}/yt/*.mp4"))
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
for f in files:
    k = os.path.splitext(os.path.basename(f))[0]; d = dur(f); n = 40; step = max(d / n, 0.5)
    ts = [i * step + 0.2 for i in range(n) if i * step + 0.2 < d - 0.1]
    sheet = Image.new("RGB", (8*320, 5*190), (10,10,10)); dr = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory() as td:
        for i, t in enumerate(ts):
            p = f"{td}/{i}.jpg"
            subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{t:.2f}","-i",f,"-frames:v","1","-vf","scale=316:-2",p])
            if not os.path.exists(p): continue
            im = Image.open(p); im.thumbnail((316,178)); x, y = (i%8)*320, (i//8)*190
            sheet.paste(im, (x+2, y+2)); dr.rectangle([x+2,y+2,x+62,y+18], fill=(0,0,0)); dr.text((x+5,y+4), f"{t:.1f}s", fill=(255,255,0))
    sheet.save(f"{S}/strips/{k}.jpg", quality=80); print(k, f"{d:.1f}s step {step:.2f}", flush=True)
