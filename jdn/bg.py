"""Pre-baked blurred, darkened backdrops for every photo (CSS blur is too slow on the runner): public/assets/jaden-smith/bg/<key>.jpg"""
import os, glob
from PIL import Image, ImageFilter, ImageEnhance
os.makedirs("public/assets/jaden-smith/bg", exist_ok=True)
for f in glob.glob("public/assets/jaden-smith/img/*.jpg"):
    o = os.path.join("public/assets/jaden-smith/bg", os.path.basename(f))
    if os.path.exists(o): continue
    im = Image.open(f).convert("RGB"); r = max(480 / im.width, 270 / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1))
    x, y = (im.width - 480) // 2, (im.height - 270) // 2; im = im.crop((x, y, x + 480, y + 270)).filter(ImageFilter.GaussianBlur(18))
    ImageEnhance.Brightness(im).enhance(0.45).resize((1920, 1080), Image.BICUBIC).save(o, quality=82)
print(len(glob.glob("public/assets/jaden-smith/bg/*.jpg")), "backdrops")
