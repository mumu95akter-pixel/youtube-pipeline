"""Fetch the PICKED images at full size, crop (S1 head-and-shoulders / S3 cut sponsor walls), blur flagged backdrops (gaussian 25, baked),
resize to max 2400 px, then bake the era grade with FFmpeg (eq + colorbalance). -> public/images/aa/
People: p<scene>_then.jpg / p<scene>_now.jpg (+ p<scene>_now_private.jpg for S4: the THEN photo desaturated, used under the "living privately" card).
Objects: obj_<name>.jpg. Ledger -> out/adult-actresses-then-vs-now/image_ledger.json"""
import io, json, os, re, subprocess, sys, urllib.request
from PIL import Image, ImageFilter, ImageDraw, ImageOps
sys.path.insert(0, "aa")
from people import PEOPLE, slug
from picks import PK, OBJ
OUT = "public/images/aa"; os.makedirs(OUT, exist_ok=True)
S = open("aa/.scratch").read().strip(); TMP = f"{S}/full"; os.makedirs(TMP, exist_ok=True)
CANDS = json.load(open("out/adult-actresses-then-vs-now/img_cands.json", encoding="utf-8"))
GRADE = {  # baked era grades (R9). 0 = 01/52 + objects default
 0: "eq=contrast=1.03:saturation=1.02,colorbalance=rs=.03:bs=-.03",
 1: "eq=contrast=0.97:saturation=0.88:gamma=1.02,colorbalance=rs=.06:gs=.02:bs=-.06:rh=.04:bh=-.05",
 2: "eq=contrast=1.06:saturation=1.07:brightness=.015,colorbalance=rs=.03:bs=-.02",
 3: "eq=contrast=1.04,colorbalance=rs=-.03:gs=.01:bs=.04:rh=.03:bh=-.03",
 4: "eq=contrast=1.06:saturation=1.04,colorbalance=rs=.02:bs=.04:rm=.02:bm=.02",
}
BLUR = {("27_joanna_angel", "then"), ("25_stormy_daniels", "then")}           # S3: sponsor backdrop -> blur outside the face ellipse
UA = {"User-Agent": "Mozilla/5.0 (compatible; image-prep)"}
UA_WM = {"User-Agent": "SlotReviewImageFetcher/1.0 (video research; python-urllib)"}   # Wikimedia asks for a descriptive UA; throttle to avoid 429
ONLY = set(filter(None, os.environ.get("ONLY", "").split(",")))   # redo just these output paths
import time

def fetch(c):
    big = None
    if c.get("image") and "/thumb/" in c["image"]:   # Wikimedia standard thumbnail sizes (originals get rate-limited)
        w = 1920 if (c.get("fw") or 0) > 1920 else 1280 if (c.get("fw") or 0) > 1280 else None
        if w: big = re.sub(r"/\d+px-", f"/{w}px-", c["image"])
    for u in (c.get("full"), big, c.get("image")):
        if not u: continue
        try:
            wm = "wikimedia.org" in u
            if wm: time.sleep(4)
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA_WM if wm else UA), timeout=40).read()
            im = Image.open(io.BytesIO(b)); im = ImageOps.exif_transpose(im).convert("RGB")
            if im.width >= 300: return im, u
        except Exception as e: print("  fetch fail", u[:90], str(e)[:60])
    return None, None

def crop(im, box):
    if not box: return im
    x0, y0, x1, y1 = box; W, H = im.size
    return im.crop((int(x0*W), int(y0*H), int(x1*W), int(y1*H)))

def blur_backdrop(im):
    W, H = im.size; m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
    d.ellipse((W*.18, H*.02, W*.82, H*.98), fill=255); m = m.filter(ImageFilter.GaussianBlur(W*.04))
    return Image.composite(im, im.filter(ImageFilter.GaussianBlur(25)), m)

def save(im, path, era, gray=False):
    if max(im.size) > 2400: im.thumbnail((2400, 2400), Image.LANCZOS)
    if min(im.size) < 900:                      # small sources: gentle upscale so Ken Burns never shows blocks
        f = 900 / min(im.size); im = im.resize((int(im.width*f), int(im.height*f)), Image.LANCZOS)
    tmp = path + ".tmp.png"; im.save(tmp)
    vf = GRADE[era] + (",hue=s=0.15" if gray else "")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-vf", vf, "-q:v", "3", path], check=True); os.remove(tmp)
    return im.size

LP = "out/adult-actresses-then-vs-now/image_ledger.json"
ledger = json.load(open(LP, encoding="utf-8")) if ONLY and os.path.exists(LP) else {}
by_slug = {slug(p["name"]): p for p in PEOPLE}
for key, roles in PK.items():
    sl = re.sub(r"^x?\d\d_", "", key); p = by_slug.get(sl)
    for role, (idx, box, note) in roles.items():
        c = CANDS[key][idx]
        if role.startswith("obj:"):
            path = f"{OUT}/obj_{role[4:]}.jpg"; era = 0
        else:
            path = f"{OUT}/p{p['scene']:02d}_{role}.jpg"; era = p["era"]
        if ONLY and path not in ONLY: continue
        im, u = fetch(c)
        if im is None: print("MISSING", key, role); continue
        im = crop(im, box)
        if (key, role) in BLUR: im = blur_backdrop(im)
        sz = save(im, path, era)
        ledger[path] = dict(key=key, role=role, idx=idx, note=note, src=c.get("url") or u, file_url=u, title=c.get("title"), lic=c.get("lic"),
                            artist=c.get("artist"), origin=c.get("origin"), size=sz, scene=p["scene"] if p and not role.startswith("obj:") else None)
        if p and p["priv"] and role == "then":   # S4: NOW panel = same working-years photo, desaturated, under the text card
            save(crop(im, None), f"{OUT}/p{p['scene']:02d}_now_private.jpg", era, gray=True)
            ledger[f"{OUT}/p{p['scene']:02d}_now_private.jpg"] = dict(ledger[path], role="now_private")
        print("ok", path, sz, flush=True)
for key, v in OBJ.items():
    idx, box = (v, None) if isinstance(v, int) else v
    c = CANDS[key][idx]; name = re.sub(r"^\d\d_", "", key); path = f"{OUT}/obj_{name}.jpg"
    if ONLY and path not in ONLY: continue
    im, u = fetch(c)
    if im is None: print("MISSING", key); continue
    sz = save(crop(im, box), path, 0)
    ledger[path] = dict(key=key, role="object", idx=idx, src=c.get("url") or u, file_url=u, title=c.get("title"), lic=c.get("lic"), artist=c.get("artist"), origin=c.get("origin"), size=sz)
    print("ok", path, sz, flush=True)
json.dump(ledger, open("out/adult-actresses-then-vs-now/image_ledger.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("images:", len(ledger))
