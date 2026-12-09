"""Fetch the PICKED images at full size (or grab a frame from a local clip window), crop (S1 head-and-shoulders, S2 logos),
resize to max 2400 px (min side 900), bake a neutral-bright grade (brief: era colour lives in the graphics, not the photos).
-> public/images/as2/p<scene>_then.jpg / p<scene>_now.jpg / obj_<scene>_<name>.jpg ; ledger -> out/adult-stars-part2/image_ledger.json
    python videos/adult-stars-part2/prep_images.py            # all missing
    ONLY=public/images/as2/p03_now.jpg python ...             # redo some"""
import io, json, os, re, subprocess, sys, time, urllib.request
from PIL import Image, ImageOps
sys.path.insert(0, "videos/adult-stars-part2")
from people import PEOPLE
from picks import PK

OUT = "public/images/as2"; os.makedirs(OUT, exist_ok=True)
S = open("videos/adult-stars-part2/.scratch").read().strip(); TMP = f"{S}/as2full"; os.makedirs(TMP, exist_ok=True)
WIN = "out/adult-stars-part2/windows"
CANDS = json.load(open("out/adult-stars-part2/img_cands.json", encoding="utf-8"))
GRADE = "eq=contrast=1.03:saturation=1.03:brightness=0.01"
UA = {"User-Agent": "Mozilla/5.0 (compatible; image-prep)"}
UA_WM = {"User-Agent": "SlotReviewImageFetcher/1.0 (video research; python-urllib)"}
ONLY = set(filter(None, os.environ.get("ONLY", "").split(",")))
LP = "out/adult-stars-part2/image_ledger.json"
ledger = json.load(open(LP, encoding="utf-8")) if os.path.exists(LP) else {}
BY = {p["scene"]: p for p in PEOPLE}


def fetch(c):
    big = None
    if c.get("image") and "/thumb/" in c["image"]:
        w = 1920 if (c.get("fw") or 0) > 1920 else 1280 if (c.get("fw") or 0) > 1280 else None
        if w: big = re.sub(r"/\d+px-", f"/{w}px-", c["image"])
    for u in (big, c.get("full"), c.get("image")):
        if not u: continue
        try:
            wm = "wikimedia.org" in u
            if wm: time.sleep(3)
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA_WM if wm else UA), timeout=40).read()
            im = Image.open(io.BytesIO(b)); im = ImageOps.exif_transpose(im).convert("RGB")
            if im.width >= 300: return im, u
        except Exception as e: print("  fetch fail", u[:90], str(e)[:60])
    return None, None


def frame(win, t):
    p = f"{TMP}/{win}_{t}.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", f"{WIN}/{win}.mp4", "-frames:v", "1", p], check=True)
    return Image.open(p).convert("RGB")


def crop(im, box):
    if not box: return im
    x0, y0, x1, y1 = box; W, H = im.size
    return im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))


def save(im, path):
    if max(im.size) > 2400: im.thumbnail((2400, 2400), Image.LANCZOS)
    if min(im.size) < 900:
        f = 900 / min(im.size); im = im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS)
    tmp = path + ".tmp.png"; im.save(tmp)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-vf", GRADE, "-q:v", "3", path], check=True); os.remove(tmp)
    return im.size


for key, roles in PK.items():
    sc = int(key[:2])
    for role, (idx, box, note) in roles.items():
        path = f"{OUT}/obj_{sc:02d}_{role[4:]}.jpg" if role.startswith("obj:") else f"{OUT}/p{sc:02d}_{role}.jpg"
        if ONLY and path not in ONLY: continue
        if not ONLY and path in ledger and os.path.exists(path): continue
        if isinstance(idx, str) and idx.startswith("win:"):
            win, t = idx[4:].split("@")
            im, u, c = frame(win, float(t)), f"local window {win}@{t}s", {"origin": "clip", "title": win}
        else:
            c = CANDS[key][idx]; im, u = fetch(c)
        if im is None: print("MISSING", key, role); continue
        sz = save(crop(im, box), path)
        ledger[path] = dict(key=key, role=role, idx=idx, note=note, src=c.get("url") or u, file_url=u, title=c.get("title"),
                            lic=c.get("lic"), artist=c.get("artist"), origin=c.get("origin"), size=sz, scene=sc)
        json.dump(ledger, open(LP, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print("ok", path, sz, flush=True)
print("images:", len(ledger))
