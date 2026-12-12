"""Pexels video candidates for plan.PXQ (landscape, >= 1920 wide, >= 4 s). Meta -> out/supermodels-90s/px_cands.json.
Review sheets: 6 keys per sheet, one row per key = 6 candidates x 2 frames (early, late) -> SCRATCH/smpx/pxsheet_NN.jpg"""
import io, json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
sys.path.insert(0, "videos/supermodels-90s")
from plan import PXQ
S = open("videos/supermodels-90s/.scratch").read().strip(); D = f"{S}/smpx"; os.makedirs(D, exist_ok=True)
KEY = os.environ["PEXELS_API_KEY"]; MP = "out/supermodels-90s/px_cands.json"
meta = json.load(open(MP, encoding="utf-8")) if os.path.exists(MP) else {}
H = {"Authorization": KEY, "User-Agent": "Mozilla/5.0"}


def api(q):
    u = "https://api.pexels.com/videos/search?" + urllib.parse.urlencode({"query": q, "per_page": 20, "orientation": "landscape"})
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30))


def img(u):
    try: return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read())).convert("RGB")
    except Exception: return None


for k, q in PXQ.items():
    if k in meta and meta[k]["q"] == q: continue
    try: d = api(q)
    except Exception as e: print(k, "fail", e); continue
    c = []
    for v in d.get("videos", []):
        hd = [f for f in v["video_files"] if (f.get("width") or 0) >= 1920 and f["file_type"] == "video/mp4"]
        if not hd or v["duration"] < 4: continue
        pics = [p["picture"] for p in v.get("video_pictures", [])]
        if len(pics) >= 3: pics = [pics[1], pics[-2]]
        c.append({"id": v["id"], "url": v["url"], "dur": v["duration"], "user": v["user"]["name"], "user_url": v["user"]["url"], "pics": pics[:2]})
        if len(c) == 6: break
    meta[k] = {"q": q, "cands": c}; json.dump(meta, open(MP, "w", encoding="utf-8"), indent=0); print(k, len(c), flush=True); time.sleep(0.3)

keys = list(PXQ)
TW, TH = 140, 79
for si in range(0, len(keys), 6):
    ks = keys[si:si + 6]; sheet = Image.new("RGB", (130 + 6 * (2 * TW + 14), len(ks) * (TH + 22)), (12, 12, 12)); dr = ImageDraw.Draw(sheet)
    for r, k in enumerate(ks):
        y = r * (TH + 22); dr.text((2, y + 30), k[:18], fill=(255, 220, 80))
        for i, v in enumerate(meta[k]["cands"]):
            x = 130 + i * (2 * TW + 14); dr.text((x, y + 2), f"{i}  {v['dur']}s", fill=(255, 255, 0))
            with ThreadPoolExecutor(2) as ex: ims = list(ex.map(img, v["pics"]))
            for j, im in enumerate(ims):
                if im: im.thumbnail((TW, TH)); sheet.paste(im, (x + j * (TW + 2), y + 16))
    sheet.save(f"{D}/pxsheet_{si // 6:02d}.jpg", quality=80)
print("sheets", (len(keys) + 5) // 6)
