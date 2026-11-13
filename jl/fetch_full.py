"""Download FULL-RES images for every img:<key>_<i> used in slot_map.json (+ extra keys used by graphics).
-> public/assets/jennifer-lawrence/img/<key>_<i>.jpg (max 2560 px, q90). Records the actual source in out/jennifer-lawrence/img_used.json.
A dead link is reported (never silently swapped)."""
import json, os, io, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
O = "out/jennifer-lawrence"; D = "public/assets/jennifer-lawrence/img"; os.makedirs(D, exist_ok=True)
IMG = json.load(open(f"{O}/img_cands.json")); slots = json.load(open(f"{O}/slot_map.json"))["slots"]
EXTRA = sys.argv[1:]
keys = sorted({s["asset"][4:] for s in slots if s["asset"].startswith("img:")} | set(EXTRA) |
              {o.split(":", 1)[1].split("@")[0] for s in slots for o in s["ov"] if o.startswith("photo:")})
UP = f"{O}/img_used.json"; used = json.load(open(UP)) if os.path.exists(UP) else {}
def one(k):
    out = f"{D}/{k}.jpg"
    if os.path.exists(out) and k in used: return k, "cached"
    a, i = k.rsplit("_", 1); c = IMG[a][int(i)]
    import time
    err = ""
    for u in (c.get("full"), c.get("image")):
      for att in range(5):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "SlotReviewImageFetcher/1.0 (video research; python-urllib)", "Referer": c.get("url") or ""}), timeout=40).read()
            im = Image.open(io.BytesIO(b)); im.load(); im = im.convert("RGB")
            if im.width < 700 and im.height < 700: err = f"too small {im.width}x{im.height}"; break
            im.thumbnail((2560, 2560)); im.save(out, quality=90)
            used[k] = dict(src=c.get("url"), img=u, title=c.get("title"), lic=c.get("lic"), artist=c.get("artist"), origin=c.get("origin"), w=im.width, h=im.height)
            return k, f"ok {im.width}x{im.height}"
        except Exception as e:
            err = str(e)[:80]
            if "429" in err: time.sleep(4 * (att + 1)); continue
            break
    return k, "FAILED " + err
with ThreadPoolExecutor(2) as ex: res = list(ex.map(one, keys))
json.dump(used, open(UP, "w"), indent=1)
for k, r in res:
    if r != "cached": print(k, r)
print("failed:", [k for k, r in res if r.startswith("FAILED")])
