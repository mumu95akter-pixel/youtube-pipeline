"""Pre-blurred 16:9 backgrounds for the photos (no live blur) -> public/images/as2/bg/<name>.jpg (960x540, gaussian 30, darkened)."""
import glob, os
from PIL import Image, ImageFilter, ImageEnhance
os.makedirs("public/images/as2/bg", exist_ok=True)
for f in glob.glob("public/images/as2/*.jpg"):
    out = "public/images/as2/bg/" + os.path.basename(f)
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(f): continue
    im = Image.open(f).convert("RGB"); W, H = 960, 540; r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1)); x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(30)); im = ImageEnhance.Brightness(im).enhance(0.55)
    im.save(out, quality=80)
print(len(glob.glob("public/images/as2/bg/*.jpg")))
