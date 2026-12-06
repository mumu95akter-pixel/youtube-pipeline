"""Frame strips for picking picture ranges: 1 frame every STEP s (source time labelled) -> SCRATCH/strips/<id>.jpg"""
import os, subprocess, sys, glob, shutil
from PIL import Image, ImageDraw
S = open("videos/warren-buffett/.scratch").read().strip(); O = f"{S}/strips"; os.makedirs(O, exist_ok=True)
STEP = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
for src in sorted(glob.glob(f"{S}/yt/*.mp4")):
    v = os.path.basename(src)[:-4]; out = f"{O}/{v}.jpg"
    if os.path.exists(out): continue
    off = float(v.rsplit("_", 1)[1]) if v.count("_") and v.rsplit("_", 1)[1].isdigit() and v.startswith(("7NCp", "pgG8", "AKx5", "Iou", "KRG", "EUj")) else 0.0
    tmp = f"{S}/_fr"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"fps=1/{STEP},scale=192:108:force_original_aspect_ratio=decrease,pad=192:108:(ow-iw)/2:(oh-ih)/2", f"{tmp}/%04d.jpg"], check=True)
    fr = sorted(os.listdir(tmp)); cols = 10; rows = (len(fr) + cols - 1) // cols
    sh = Image.new("RGB", (cols * 196, rows * 124 + 20), (0, 0, 0)); d = ImageDraw.Draw(sh); d.text((4, 4), v, fill=(0, 255, 255))
    for i, f in enumerate(fr):
        x, y = (i % cols) * 196, 20 + (i // cols) * 124; sh.paste(Image.open(f"{tmp}/{f}"), (x, y + 14)); d.text((x + 2, y + 1), f"{off + (i + 0.5) * STEP:.0f}s", fill=(255, 255, 0))
    sh.save(out, quality=80); print(v, len(fr))
