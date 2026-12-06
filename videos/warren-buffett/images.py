"""Stills for the render (R7): longest side <= 2400 px, grade baked in, plus a blurred 1920x1080 fill.
-> public/assets/warren-buffett/img/<key>.jpg and public/assets/warren-buffett/bg/<key>.jpg; writes out/warren-buffett/images.json."""
import json, os, sys
from PIL import Image, ImageEnhance, ImageFilter, ImageStat
sys.path.insert(0, "videos/warren-buffett"); from picks import ALL
S = open("videos/warren-buffett/.scratch").read().strip(); O = "out/warren-buffett"; D = "public/assets/warren-buffett"
for d in ("img", "bg"): os.makedirs(f"{D}/{d}", exist_ok=True)
slots = json.load(open(f"{O}/slot_map.json", encoding="utf-8"))["slots"]
keys = list(dict.fromkeys([s["asset"][4:] for s in slots if s["asset"].startswith("img:")] + ALL))
meta = {}
# C6: crop away on-screen text (book cover, photo caption)
CROP = {"benjamin_graham_1": (0.52, 0.0, 1.0, 1.0), "buffett_young_5": (0.0, 0.0, 1.0, 0.9), "peter_buffett_6": (0.0, 0.04, 0.42, 1.0)}   # Peter: left half only (right half is a second, upside-down shot)
def mono(im):
    h = im.convert("HSV"); return ImageStat.Stat(h).mean[1] < 22
for k in keys:
    src = f"{S}/full/{k}.jpg"
    im = Image.open(src); im = im.convert("RGB")
    if k in CROP: l, t, r, bt = CROP[k]; im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(bt * im.height)))
    if max(im.size) > 2400: im.thumbnail((2400, 2400), Image.LANCZOS)
    bw = mono(im)
    if bw:   # archive B&W: a touch of contrast and a faint warm tone
        g = ImageEnhance.Contrast(im.convert("L").convert("RGB")).enhance(1.06)
        r, gg, b = g.split(); im = Image.merge("RGB", (r.point(lambda v: min(255, int(v * 1.03 + 2))), gg, b.point(lambda v: int(v * 0.95))))
    else:    # colour: warm documentary grade, gentle on faces
        im = ImageEnhance.Contrast(im).enhance(1.04); im = ImageEnhance.Color(im).enhance(0.95)
        r, gg, b = im.split(); im = Image.merge("RGB", (r.point(lambda v: min(255, int(v * 1.02 + 1))), gg, b.point(lambda v: int(v * 0.97))))
    im.save(f"{D}/img/{k}.jpg", quality=90, optimize=True)
    # blurred fill so portrait images never show bars
    w, h = im.size; sc = max(1920 / w, 1080 / h); bg = im.resize((max(1920, int(w * sc) + 1), max(1080, int(h * sc) + 1)), Image.BILINEAR)
    x, y = (bg.width - 1920) // 2, (bg.height - 1080) // 2; bg = bg.crop((x, y, x + 1920, y + 1080)).resize((480, 270)).filter(ImageFilter.GaussianBlur(10)).resize((1920, 1080), Image.BILINEAR)
    bg = ImageEnhance.Brightness(bg).enhance(0.45); bg.save(f"{D}/bg/{k}.jpg", quality=80)
    meta[k] = {"w": im.width, "h": im.height, "bw": bw}
json.dump(meta, open(f"{O}/images.json", "w"), indent=0)
print("images", len(meta), "max side", max(max(v["w"], v["h"]) for v in meta.values()))
