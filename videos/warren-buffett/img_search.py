"""Image candidates per key (THUMBNAILS for review; 'full' = URL fetched later by videos/jennifer-lawrence/fetch_full.py for picked images only). Wikimedia Commons first (licence metadata), then DuckDuckGo.
Query value: "commons:<query>" | "<ddg query>" | "commons:<q>||<ddg q>" (both, commons first).
-> SCRATCH/img/<key>_<i>.jpg + sheet_<key>.jpg; meta -> out/warren-buffett/img_cands.json (merged, cached per key)."""
import sys, os, io, json, urllib.request, urllib.parse, time, re, html
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
from ddgs import DDGS
S = open("videos/warren-buffett/.scratch").read().strip(); D = f"{S}/img"; os.makedirs(D, exist_ok=True)
UA = {"User-Agent": "SlotReviewImageFetcher/1.0 (video research; python-urllib)"}
BAD = ("alamy","shutterstock","gettyimages","istockphoto","dreamstime","depositphotos","123rf","stock.adobe","vecteezy","bigstock","pond5",
       "agefotostock","ytimg","pinimg","newscom","zumapress","granger","bridgeman","mediastorehouse","fineartamerica","redbubble","etsy","ebay",
       "rexfeatures","shutterstock","wireimage","pressassociation","imago-images","sipa","abacapress","backgrid","splashnews","x17online")
Q = json.load(open(sys.argv[1], encoding="utf-8")); MAXN = int(sys.argv[2]) if len(sys.argv) > 2 else 10
MP = "out/warren-buffett/img_cands.json"; meta = json.load(open(MP)) if os.path.exists(MP) else {}
def get(u, minw=120, minh=120):
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers=UA | {"User-Agent": "Mozilla/5.0"}), timeout=25).read()
        if len(b) > 25e6: return None
        im = Image.open(io.BytesIO(b)); im.load(); im = im.convert("RGB")
        return im if im.width >= minw and im.height >= minh else None
    except Exception: return None
def strip(s): return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()
def commons(q):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", generator="search", gsrnamespace=6, gsrsearch=q, gsrlimit=20,
         prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=480))
    try: j = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
    except Exception as e: print("commons fail", q, e); return []
    pages = sorted(j.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)); out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]; em = ii.get("extmetadata", {})
        if not re.search(r"\.(jpe?g|png|webp)$", p["title"], re.I): continue
        if (ii.get("width") or 0) < 800 and (ii.get("height") or 0) < 800: continue
        th = ii.get("thumburl") or ii.get("url"); full = re.sub(r"/480px-", "/2400px-", th) if (ii.get("width") or 0) > 2400 else ii.get("url")
        out.append(dict(image=th, full=full, fw=ii.get("width"), fh=ii.get("height"), url=ii.get("descriptionurl"), title=p["title"][5:],
                        lic=strip(em.get("LicenseShortName", {}).get("value")), artist=strip(em.get("Artist", {}).get("value"))[:80],
                        date=strip(em.get("DateTimeOriginal", {}).get("value"))[:20], origin="commons"))
    return out
def ddg(q):
    for a in range(3):
        try: return [dict(image=r["thumbnail"], full=r["image"], fw=int(r.get("width") or 0), fh=int(r.get("height") or 0), url=r.get("url"), title=r.get("title"), origin="ddg")
                     for r in DDGS(timeout=15).images(q, max_results=30) if int(r.get("width") or 0) >= 800 and int(r.get("height") or 0) >= 600]
        except Exception: time.sleep(5)
    return []
for k, q in Q.items():
    if k in meta and meta[k]: continue
    res = []
    for part in q.split("||"):
        res += commons(part[8:]) if part.startswith("commons:") else ddg(part)
    res = [r for r in res if r["image"] and not any(b in (r["full"] + (r.get("url") or "")).lower() for b in BAD)]
    with ThreadPoolExecutor(8) as ex: ims = list(ex.map(lambda r: get(r["image"]), res))
    ok = [(r, im) for r, im in zip(res, ims) if im][:MAXN]
    meta[k] = []
    sheet = Image.new("RGB", (5*300, 2*230), (15,15,15)); d = ImageDraw.Draw(sheet)
    for i, (r, im) in enumerate(ok):
        p = f"{D}/{k}_{i}.jpg"; im.save(p, quality=90)
        meta[k].append(dict(r, thumb=p, w=r["fw"], h=r["fh"], q=q))
        t = im.copy(); t.thumbnail((294, 196)); x, y = (i%5)*300, (i//5)*230
        sheet.paste(t, (x+3, y+30)); d.text((x+3, y+2), f"{i} {r['fw']}x{r['fh']} {r['origin'][:1]}", fill=(255,255,0))
        d.text((x+3, y+15), (r.get("date") or r.get("title") or "")[:44], fill=(170,170,170))
    sheet.save(f"{D}/sheet_{k}.jpg", quality=80); print(k, len(ok), flush=True)
    json.dump(meta, open(MP, "w"), indent=1); time.sleep(1.0)
