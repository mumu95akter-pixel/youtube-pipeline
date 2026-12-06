"""Full-resolution originals for every still used -> SCRATCH/full/<key>.jpg (falls back to the review copy if the original fails)."""
import json, os, sys, io, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0, "videos/warren-buffett"); from picks import ALL
S = open("videos/warren-buffett/.scratch").read().strip(); O = "out/warren-buffett"; os.makedirs(f"{S}/full", exist_ok=True)
ic = json.load(open(f"{O}/img_cands.json"))
slots = json.load(open(f"{O}/slot_map.json", encoding="utf-8"))["slots"]
keys = list(dict.fromkeys([s["asset"][4:] for s in slots if s["asset"].startswith("img:")] + ALL))
def get(k):
    out = f"{S}/full/{k}.jpg"
    if os.path.exists(out): return k, "cached"
    b, i = k.rsplit("_", 1); c = ic[b][int(i)]
    for u in (c.get("full"), c.get("image")):
        if not u: continue
        try:
            data = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Referer": c.get("url", "")}), timeout=40).read()
            im = Image.open(io.BytesIO(data)); im.load(); im = im.convert("RGB")
            th = Image.open(f"{S}/img/{k}.jpg")
            if abs(im.width / im.height - th.width / th.height) > 0.05: continue      # not the same picture
            if im.width < th.width: continue
            im.save(out, quality=95); return k, f"{im.width}x{im.height}"
        except Exception as e: err = repr(e)[:80]
    Image.open(f"{S}/img/{k}.jpg").convert("RGB").save(out, quality=95); return k, "FALLBACK review copy"
with ThreadPoolExecutor(8) as ex:
    for k, r in ex.map(get, keys): print(k, r, flush=True)
