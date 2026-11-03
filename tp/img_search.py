"""Image candidates per key -> SCRATCH/img/<key>_<i>.jpg + sheet_<key>.jpg, meta -> out/trump-plaza/img_cands.json (merged)."""
import sys, os, io, json, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
from ddgs import DDGS
S = open("tp/.scratch").read().strip(); D = f"{S}/img"; os.makedirs(D, exist_ok=True)
BAD = ("alamy","shutterstock","gettyimages","istockphoto","dreamstime","depositphotos","123rf","stock.adobe","vecteezy","bigstock","pond5",
       "agefotostock","ytimg","pinimg","newscom","zumapress","granger","bridgeman","mediastorehouse","fineartamerica","redbubble","etsy","ebay")
Q = json.load(open(sys.argv[1]))
MP = "out/trump-plaza/img_cands.json"; meta = json.load(open(MP)) if os.path.exists(MP) else {}
def get(u):
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read()
        if len(b) > 15e6: return None
        im = Image.open(io.BytesIO(b)); im.load(); im = im.convert("RGB")
        return im if im.width >= 800 and im.height >= 500 else None
    except Exception: return None
for k, q in Q.items():
    if k in meta and meta[k]: continue
    res = []
    for a in range(3):
        try: res = list(DDGS().images(q, max_results=24)); break
        except Exception as e: time.sleep(4)
    res = [r for r in res if not any(b in (r.get("image","")+r.get("url","")).lower() for b in BAD)]
    with ThreadPoolExecutor(8) as ex: ims = list(ex.map(lambda r: get(r["image"]), res))
    ok = [(r, im) for r, im in zip(res, ims) if im][:10]
    meta[k] = []
    sheet = Image.new("RGB", (5*300, 2*190), (15,15,15)); d = ImageDraw.Draw(sheet)
    for i, (r, im) in enumerate(ok):
        p = f"{D}/{k}_{i}.jpg"; im.save(p, quality=90)
        meta[k].append({"file": p, "src": r.get("url"), "img": r.get("image"), "title": r.get("title"), "w": im.width, "h": im.height, "q": q})
        t = im.copy(); t.thumbnail((294, 166)); x, y = (i%5)*300, (i//5)*190
        sheet.paste(t, (x+3, y+20)); d.text((x+3, y+3), f"{i} {im.width}x{im.height}", fill=(255,255,0))
    sheet.save(f"{D}/sheet_{k}.jpg", quality=80); print(k, len(ok), flush=True)
    json.dump(meta, open(MP, "w"), indent=1); time.sleep(1.5)
