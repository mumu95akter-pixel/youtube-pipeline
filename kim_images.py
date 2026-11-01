"""Download images for the Kim / Lewis Hamilton video using DuckDuckGo.
Saves to public/assets/kim/scene-NN/ and writes out/kim/img.log.

Usage: py kim_images.py
"""
import hashlib, json, os, re, time, urllib.request
from ddgs import DDGS
from ddgs.exceptions import DDGSException

OUT_BASE = "public/assets/kim"
LOG      = "out/kim/img.log"
os.makedirs("out/kim", exist_ok=True)
ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

WATERMARK = (
    "alamy.com", "shutterstock.com", "gettyimages.", "istockphoto.com",
    "dreamstime.com", "depositphotos.com", "123rf.com", "stock.adobe.com",
    "bigstockphoto.com", "vecteezy.com", "pond5.com", "agefotostock.com",
)
REJECT = (
    "logo", "icon", "clipart", "vector", "ai-generated", "midjourney", "dall-e",
    "dalle", "stable-diffusion", "gemini_generated", "generated_image",
    "youtube.com", "ytimg", "thumbnail", "maxresdefault",
)
MAGIC = {b"\xff\xd8\xff": ".jpg", b"\x89PNG": ".png", b"RIFF": ".webp"}

def ok_url(url):
    url_l = url.lower()
    if any(d in url_l for d in WATERMARK):
        return False
    if any(r in url_l for r in REJECT):
        return False
    return True

def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            data = r.read(15*1024*1024)
    except Exception as e:
        return None, str(e)
    ext = next((v for k, v in MAGIC.items() if data[:4].startswith(k[:4])), None)
    if not ext:
        return None, "unknown format"
    out = path.rsplit(".", 1)[0] + ext
    open(out, "wb").write(data)
    return out, None

def search(ddgs, query, n=6):
    for attempt in range(3):
        try:
            return list(ddgs.images(query, max_results=n, safesearch="moderate"))
        except DDGSException as e:
            time.sleep(2 ** (attempt + 1))
    return []

# (scene, slot_name, query, required)
QUERIES = [
    # scene_01
    (1, "img-01", "Citizen Kim book cover Jonathan Van Meter Viking 2026", True),
    (1, "img-02", "Lewis Hamilton Ferrari Austin press conference 2026", True),
    (1, "img-03", "Kim Kardashian Kanye West Uganda 2018 president", False),

    # scene_02
    (2, "img-01", "Jonathan Van Meter journalist portrait author", True),
    (2, "img-02", "Kim Kardashian Vogue magazine cover 2019", True),
    (2, "img-03", "Kris Jenner celebrity news photo 2024", True),
    (2, "img-04", "Citizen Kim book inside pages reading", False),

    # scene_03
    (3, "img-01", "Kim Kardashian Kanye West Uganda 2018 visit Africa", True),
    (3, "img-02", "Kim Kardashian Kanye West divorce 2022 headline", True),
    (3, "img-03", "Farnaz Farjam KUWTK producer photo", False),

    # scene_04
    (4, "img-01", "Kim Kardashian Kanye West fashion style 2012 2013", True),
    (4, "img-02", "Donda West Kanye mother photo", True),
    (4, "img-03", "Bianca Censori photo 2024", True),
    (4, "img-04", "patterned carpet fabric texture neutral stock", False),

    # scene_05
    (5, "img-01", "Los Angeles Review of Books website screenshot Citizen Kim", False),
    (5, "img-02", "MJ Corey book author photo Kardashian", False),
    (5, "img-03", "Kris Jenner Kylie Jenner together photo", True),

    # scene_06
    (6, "img-01", "Kim Kardashian Kardashians Hulu show still 44 percent British", False),
    (6, "img-02", "Ferrari F1 car number 44 Lewis Hamilton 2026", True),
    (6, "img-03", "Kim Kardashian Lewis Hamilton Aspen New Year 2026", False),
    (6, "img-04", "Chicago West Kim Kardashian daughter golden retriever Halo dog", False),

    # scene_07
    (7, "img-01", "Mexico City skyline Zocalo aerial 2024", True),
    (7, "img-02", "Autodromo Hermanos Rodriguez Mexico GP F1 circuit", True),
    (7, "img-03", "All's Fair Hulu series key art poster", False),
]

log = []
with DDGS() as ddgs:
    for scene, slot, query, required in QUERIES:
        d = f"{OUT_BASE}/scene-{scene:02d}"
        os.makedirs(d, exist_ok=True)
        path_base = f"{d}/{slot}"
        existing = [f for f in os.listdir(d) if f.startswith(slot)]
        if existing:
            print(f"  exists {scene}/{slot}", flush=True)
            log.append(dict(scene=scene, slot=slot, query=query, status="exists", file=f"assets/kim/scene-{scene:02d}/{existing[0]}"))
            continue

        print(f"  searching: {query[:60]}...", flush=True)
        results = search(ddgs, query)
        saved = None
        for r in results:
            url = r.get("image", "")
            if not url or not ok_url(url):
                continue
            saved, err = download(url, path_base + ".jpg")
            if saved:
                rel = f"assets/kim/scene-{scene:02d}/{os.path.basename(saved)}"
                print(f"    OK  {os.path.basename(saved)}  ({r.get('width','?')}x{r.get('height','?')})", flush=True)
                log.append(dict(scene=scene, slot=slot, query=query, status="ok", file=rel, source=url, title=r.get("title","")))
                break
            else:
                print(f"    skip {url[:60]}: {err}", flush=True)

        if not saved:
            print(f"  {'MISSING (required)' if required else 'no result'}: {slot}", flush=True)
            log.append(dict(scene=scene, slot=slot, query=query, status="missing", required=required))
        time.sleep(0.4)

json.dump(log, open(LOG, "w"), indent=1)
print(f"\nDone. {sum(1 for l in log if l['status']=='ok')} downloaded, {sum(1 for l in log if l['status']=='missing')} missing")
