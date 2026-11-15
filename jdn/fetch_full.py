"""Download FULL-RES images for every img:<key>_<i> used in slot_map.json (+ extra keys used by graphics).
-> public/assets/jaden-smith/img/<key>_<i>.jpg (max 2560 px, q90). Records the actual source in out/jaden-smith/img_used.json.
A dead link is reported (never silently swapped)."""
import json, os, io, sys, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
O = "out/jaden-smith"; D = "public/assets/jaden-smith/img"; os.makedirs(D, exist_ok=True)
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
    import re
    full = c.get("full") or ""
    if "/thumb/" in full and "wikimedia" in full: full = re.sub(r"/thumb(/.+?)/[^/]+$", lambda q: q.group(1), full).replace("thumb.wikimedia.org", "upload.wikimedia.org")   # original file, not the 500px thumb
    from urllib.parse import urlparse
    site = "https://" + urlparse(c.get("url") or full).netloc + "/"
    for u in (urllib.parse.quote(full, safe=":/?=&%#,+()~;@!$'*"), c.get("image")):
      for att in range(5):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36" if "wikimedia" not in u else "SlotReviewImageFetcher/1.0 (video research; python-urllib)", "Referer": site}), timeout=40).read()
            im = Image.open(io.BytesIO(b)); im.load(); im = im.convert("RGB")
            if im.width < 800 and im.height < 800: err = f"too small {im.width}x{im.height}"; break
            im.thumbnail((2560, 2560)); im.save(out, quality=90)
            used[k] = dict(src=c.get("url"), img=u, title=c.get("title"), lic=c.get("lic"), artist=c.get("artist"), origin=c.get("origin"), w=im.width, h=im.height)
            return k, f"ok {im.width}x{im.height}"
        except Exception as e:
            err = (err + " | " if err else "") + f"{u[:50]}: {str(e)[:60]}"
            if "429" in str(e): time.sleep(4 * (att + 1)); continue
            break
    return k, "FAILED " + err
with ThreadPoolExecutor(1) as ex: res = list(ex.map(one, keys))
json.dump(used, open(UP, "w"), indent=1)
for k, r in res:
    if r != "cached": print(k, r)
print("failed:", [k for k, r in res if r.startswith("FAILED")])
