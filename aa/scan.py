"""Review scan sheets: 40 evenly spaced frames per downloaded review copy (labelled with source seconds) -> SCRATCH/scan/<id>.jpg"""
import os, subprocess, sys, json, glob
from PIL import Image, ImageDraw
S = open("aa/.scratch").read().strip(); D = f"{S}/scan"; os.makedirs(D, exist_ok=True)
SECT = json.load(open("out/adult-actresses-then-vs-now/review_sections.json"))["sect"] if os.path.exists("out/adult-actresses-then-vs-now/review_sections.json") else {}
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout or 0)
for f in sorted(glob.glob(f"{S}/yt/*.mp4")):
    v = os.path.basename(f)[:-4]; out = f"{D}/{v}.jpg"
    if os.path.exists(out): continue
    d = dur(f); n = 40; tw, th = 180, 101
    off = (SECT.get(v) or [0])[0] if v in SECT else (0)
    sheet = Image.new("RGB", (8*tw, 5*(th+14)+16), "black"); dr = ImageDraw.Draw(sheet); dr.text((2, 1), f"{v}  dur {d:.0f}s  offset {off}", fill="yellow")
    for i in range(n):
        t = (i + 0.5) * d / n; tmp = f"{D}/_t.jpg"
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{t:.2f}","-i",f,"-frames:v","1","-vf",f"scale={tw}:{th}",tmp])
        if os.path.exists(tmp):
            x, y = (i % 8)*tw, 16 + (i // 8)*(th+14); sheet.paste(Image.open(tmp), (x, y+12)); dr.text((x+2, y), f"{t:.0f}s", fill="white"); os.remove(tmp)
    sheet.save(out, quality=80); print(v, flush=True)
