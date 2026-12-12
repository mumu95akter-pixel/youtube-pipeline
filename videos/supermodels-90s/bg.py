"""Pre-blurred 16:9 photo backgrounds (no live blur) -> public/images/sm90/bg/<name>.jpg (960x540, gaussian 30, darkened)
and small grid thumbs for FACES / GRID50 -> public/images/sm90/grid/p<NN>.jpg (360x450, top-weighted crop of the THEN photo, NOW if none)."""
import glob, os
from PIL import Image, ImageFilter, ImageEnhance
D = "public/images/sm90"; os.makedirs(f"{D}/bg", exist_ok=True); os.makedirs(f"{D}/grid", exist_ok=True)
for f in glob.glob(f"{D}/*.jpg"):
    out = f"{D}/bg/" + os.path.basename(f)
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(f): continue
    im = Image.open(f).convert("RGB"); W, H = 960, 540; r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1)); x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(30)); im = ImageEnhance.Brightness(im).enhance(0.55)
    im.save(out, quality=80)
n = 0
for sc in range(2, 52):
    src = next((f"{D}/p{sc:02d}_{r}.jpg" for r in ("then", "now") if os.path.exists(f"{D}/p{sc:02d}_{r}.jpg")), None)
    if not src: continue
    im = Image.open(src).convert("RGB"); W, H = 360, 450; r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1)); x = (im.width - W) // 2; y = int((im.height - H) * 0.2)
    im.crop((x, y, x + W, y + H)).save(f"{D}/grid/p{sc:02d}.jpg", quality=85); n += 1
print("bg", len(glob.glob(f"{D}/bg/*.jpg")), "grid", n)
