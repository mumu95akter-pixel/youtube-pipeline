"""Pexels video candidates per query; sheet per query: 8 candidates x 3 frames -> SCRATCH/px/sheet_<key>.jpg; meta out/adult-stars-part2/px_cands.json"""
import json, os, sys, io, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
S = open("videos/adult-stars-part2/.scratch").read().strip(); D = f"{S}/as2px"; os.makedirs(D, exist_ok=True)
KEY = os.environ["PEXELS_API_KEY"]; Q = json.load(open(sys.argv[1]))
MP = "out/adult-stars-part2/px_cands.json"; meta = json.load(open(MP)) if os.path.exists(MP) else {}
def api(q):
    u = "https://api.pexels.com/videos/search?" + urllib.parse.urlencode({"query": q, "per_page": 15, "orientation": "landscape"})
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"Authorization": KEY, "User-Agent": "Mozilla/5.0"}), timeout=30))
def img(u):
    try: return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read())).convert("RGB")
    except Exception: return None
for k, q in Q.items():
    if k in meta: continue
    try: d = api(q)
    except Exception as e: print(k, "fail", e); continue
    c = []
    for v in d.get("videos", []):
        hd = [f for f in v["video_files"] if (f.get("width") or 0) >= 1920 and f["file_type"] == "video/mp4"]
        if not hd or v["duration"] < 4: continue
        pics = [p["picture"] for p in v.get("video_pictures", [])]
        if len(pics) >= 3: pics = [pics[1], pics[len(pics)//2], pics[-2]]
        c.append({"id": v["id"], "url": v["url"], "dur": v["duration"], "user": v["user"]["name"], "user_url": v["user"]["url"], "pics": pics})
        if len(c) == 8: break
    meta[k] = {"q": q, "cands": c}
    sheet = Image.new("RGB", (3*230+40, 8*132), (12,12,12)); dr = ImageDraw.Draw(sheet)
    for i, v in enumerate(c):
        with ThreadPoolExecutor(3) as ex: ims = list(ex.map(img, v["pics"]))
        for j, im in enumerate(ims):
            if im: im.thumbnail((226,128)); sheet.paste(im, (40+j*230, i*132+2))
        dr.text((2, i*132+4), str(i), fill=(255,255,0)); dr.text((2, i*132+20), f'{v["dur"]}s', fill=(200,200,200))
    sheet.save(f"{D}/sheet_{k}.jpg", quality=78); json.dump(meta, open(MP, "w"), indent=0); print(k, len(c), flush=True); time.sleep(0.4)
