"""Compact review sheets: 4 clips per image, 16 frames each over [a,b] -> SCRATCH/mini/<n>.jpg. Args: id:a:b ..."""
import sys, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
S = open("jdn/.scratch").read().strip(); os.makedirs(f"{S}/mini", exist_ok=True)
F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 13)
items = [x.split(":") for x in sys.argv[2:]]; name = sys.argv[1]
W, H = 152, 86
sheet = Image.new("RGB", (8*W+4, len(items)*(2*H+22)+4), (10,10,10)); d = ImageDraw.Draw(sheet)
for r, (v, a, b) in enumerate(items):
    a, b = float(a), float(b); y0 = r*(2*H+22)
    d.text((4, y0+3), v, fill=(120,200,255), font=F)
    with tempfile.TemporaryDirectory() as td:
        for i in range(16):
            t = a + (b-a)*i/15; p = f"{td}/{i}.jpg"
            subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{t:.2f}","-i",f"{S}/yt/{v}.mp4","-frames:v","1","-vf",f"scale={W-2}:{H-2}:force_original_aspect_ratio=decrease",p])
            if not os.path.exists(p): continue
            x, y = (i%8)*W+2, y0+20+(i//8)*H
            sheet.paste(Image.open(p), (x, y)); d.rectangle([x,y,x+44,y+15], fill=(0,0,0)); d.text((x+2,y+1), f"{t:.1f}", fill=(255,255,0), font=F)
sheet.save(f"{S}/mini/{name}.jpg", quality=80); print(name)
