"""Contact sheets for the Stewart tribute.

  py stewart_contact.py media   -> out/stewart/media-NN.jpg: every downloaded image + one mid-frame per clip, by scene
  (the final approval sheet, with the edit plan, is built by stewart_build.py --sheet)
"""
import glob, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

TW, TH = 384, 216
FONT = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
BIG = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)


def thumb(path):
    try:
        im = Image.open(path).convert("RGB")
    except Exception:
        return Image.new("RGB", (TW, TH), (60, 0, 0))
    im.thumbnail((TW, TH))
    bg = Image.new("RGB", (TW, TH), (20, 20, 20))
    bg.paste(im, ((TW - im.width) // 2, (TH - im.height) // 2))
    return bg


def mid_frame(clip, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", clip, "-frames:v", "1", out], check=False)
    return out


def sheet(items, title, out, cols=4):
    rows = (len(items) + cols - 1) // cols
    W, H = cols * (TW + 8) + 8, rows * (TH + 34) + 52
    sh = Image.new("RGB", (W, H), (12, 12, 12))
    d = ImageDraw.Draw(sh)
    d.text((10, 10), title, font=BIG, fill=(230, 184, 118))
    for i, (img, label) in enumerate(items):
        x, y = 8 + (i % cols) * (TW + 8), 48 + (i // cols) * (TH + 34)
        sh.paste(img, (x, y))
        d.text((x + 2, y + TH + 4), label[:58], font=FONT, fill=(235, 235, 235))
    sh.save(out, quality=82)


if __name__ == "__main__":
    tmp = os.path.join("out", "stewart", "mid")
    os.makedirs(tmp, exist_ok=True)
    for sc in range(1, 13):
        items = []
        for f in sorted(glob.glob(f"public/assets/stewart/scene-{sc:02d}/*")):
            if f.endswith((".mp4",)):
                continue
            w, h = Image.open(f).size
            items.append((thumb(f), f"IMG {os.path.basename(f)} {w}x{h}"))
        for f in sorted(glob.glob(f"public/clips/scene_{sc:02d}_*.mp4")):
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout or 0)
            p = mid_frame(f, dur / 2, os.path.join(tmp, os.path.basename(f) + ".jpg"))
            items.append((thumb(p), f"CLIP {os.path.basename(f)} {dur:.1f}s"))
        for f in sorted(glob.glob(f"public/assets/stewart/scene-{sc:02d}/stock-*.mp4")):
            p = mid_frame(f, 2, os.path.join(tmp, "stock_%02d_%s.jpg" % (sc, os.path.basename(f))))
            items.append((thumb(p), f"STOCK {os.path.basename(f)}"))
        if items:
            sheet(items, f"scene_{sc:02d}", f"out/stewart/media-{sc:02d}.jpg")
            print(sc, len(items))
