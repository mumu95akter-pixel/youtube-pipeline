"""SAFE image candidates (S1/S2). Thumbnails only, into SCRATCH/img (outside the project). Full-size files are fetched later for PICKED images only.
Query spec per key: list of parts; "cat:<Commons category>" | "commons:<search>" | "<web query with a context word>" (DuckDuckGo, safesearch=on = STRICT).
Every web URL is screened against stock-watermark and adult-domain lists BEFORE anything is downloaded.
-> SCRATCH/img/<key>_<i>.jpg + SCRATCH/img/sheet_<key>.jpg ; meta -> out/supermodels-90s/img_cands.json"""
import sys, os, io, json, urllib.request, urllib.parse, time, re, html
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
from ddgs import DDGS
S = open("videos/supermodels-90s/.scratch").read().strip(); D = f"{S}/smimg"; os.makedirs(D, exist_ok=True)
UA = {"User-Agent": "SlotReviewImageFetcher/1.0 (video research; python-urllib)"}
STOCK = ("alamy","shutterstock","gettyimages","istockphoto","dreamstime","depositphotos","123rf","stock.adobe","vecteezy","bigstock","pond5","agefotostock",
         "ytimg","pinimg","newscom","zumapress","granger","bridgeman","mediastorehouse","fineartamerica","redbubble","etsy","ebay","rexfeatures","wireimage",
         "pressassociation","imago-images","sipa","abacapress","backgrid","splashnews","x17online","tiktok","fanpop","celebmafia","hawtcelebs")
ADULT = ("swimsuit","swimwear","swim-","swim_","topless","sports-illustrated","sports illustrated","si-swim","victoria","wonderbra","pirelli","bodypaint","body-paint","body paint","beach","bra-","underwear","implied","see-through","sheer","porn","xxx","xvideo","xhamster","brazzers","adult","nude","naked","nsfw","sex","boob","busty","babe","iafd","freeones","pornstar","onlyfans","fansly",
         "erotic","playboy","penthouse","hustler","vivid","wicked","evilangel","bangbros","realitykings","naughty","milf","hentai","escort","cam4","chaturbate",
         "stripper","lingerie","bikini","hot-","sexy","hottest","imagefap","reddit","redd.it","thothub","leak","egotastic","drunkenstepfather","bustyboobs","pinup")
Q = json.load(open(sys.argv[1], encoding="utf-8")); MAXN = int(sys.argv[2]) if len(sys.argv) > 2 else 12
MP = "out/supermodels-90s/img_cands.json"; meta = json.load(open(MP, encoding="utf-8")) if os.path.exists(MP) else {}
def unsafe(*s): t = " ".join(x or "" for x in s).lower(); return any(b in t for b in STOCK + ADULT)
def get(u):
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read()
        if len(b) > 25e6: return None
        im = Image.open(io.BytesIO(b)); im.load(); im = im.convert("RGB")
        return im if im.width >= 100 and im.height >= 100 else None
    except Exception: return None
def strip(s): return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()
def commons(params):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=400, **params))
    try: j = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
    except Exception as e: print("commons fail", params, e); return []
    out = []
    for p in sorted(j.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]; em = ii.get("extmetadata", {})
        if not re.search(r"\.(jpe?g|png|webp)$", p["title"], re.I): continue
        if (ii.get("width") or 0) < 800 and (ii.get("height") or 0) < 800: continue
        out.append(dict(image=ii.get("thumburl") or ii.get("url"), full=ii.get("url"), fw=ii.get("width"), fh=ii.get("height"), url=ii.get("descriptionurl"), title=p["title"][5:],
                        lic=strip(em.get("LicenseShortName", {}).get("value")), artist=strip(em.get("Artist", {}).get("value"))[:80],
                        date=strip(em.get("DateTimeOriginal", {}).get("value"))[:20], desc=strip(em.get("ImageDescription", {}).get("value"))[:200], origin="commons"))
    return out
def cat(c): return commons(dict(generator="categorymembers", gcmtitle="Category:" + c, gcmtype="file", gcmlimit=40))
def csearch(q): return commons(dict(generator="search", gsrnamespace=6, gsrsearch=q, gsrlimit=25))
def ddg(q):
    for a in range(3):
        try: return [dict(image=r["thumbnail"], full=r["image"], fw=int(r.get("width") or 0), fh=int(r.get("height") or 0), url=r.get("url"), title=r.get("title"), origin="ddg")
                     for r in DDGS(timeout=15).images(q, safesearch="on", max_results=30) if int(r.get("width") or 0) >= 800 and int(r.get("height") or 0) >= 600]
        except Exception: time.sleep(5)
    return []
for k, parts in Q.items():
    if k in meta and meta[k] is not None and len(meta[k]) > 0: continue
    res = []
    for part in parts:
        res.append(cat(part[4:]) if part.startswith("cat:") else csearch(part[8:]) if part.startswith("commons:") else ddg(part))
    seen = set(); res2 = []; PER = int(os.environ.get("PER", "8"))
    def capped(lst):
        out = []
        for r in lst:
            if len(out) >= PER: break
            out.append(r)
        return out
    flat = []
    for lst in res:
        good = [r for r in lst if r["image"] and not (r["origin"] == "ddg" and unsafe(r["full"], r.get("url"), r.get("title")))]
        flat += capped(good)
    for r in flat:
        if not r["image"] or r["full"] in seen: continue
        if r["origin"] == "ddg" and unsafe(r["full"], r.get("url"), r.get("title")): continue   # adult / stock domain or wording: never downloaded
        if r["origin"] == "commons" and unsafe(r.get("title"), r.get("desc")) and not re.search(r"(premiere|award|festival|interview|book|conference|summit|expo)", (r.get("title") or "").lower()): continue
        seen.add(r["full"]); res2.append(r)
    with ThreadPoolExecutor(8) as ex: ims = list(ex.map(lambda r: get(r["image"]), res2))
    ok = [(r, im) for r, im in zip(res2, ims) if im][:MAXN]
    meta[k] = []
    cols = 6; rows = max(1, (len(ok) + cols - 1) // cols)
    sheet = Image.new("RGB", (cols*250, rows*215), (15,15,15)); d = ImageDraw.Draw(sheet)
    for i, (r, im) in enumerate(ok):
        p = f"{D}/{k}_{i}.jpg"; im.save(p, quality=88)
        meta[k].append(dict(r, thumb=p, q=parts))
        t = im.copy(); t.thumbnail((244, 180)); x, y = (i%cols)*250, (i//cols)*215
        sheet.paste(t, (x+3, y+32)); d.text((x+3, y+2), f"{i} {r['fw']}x{r['fh']} {r['origin'][:1]}", fill=(255,255,0))
        d.text((x+3, y+16), (r.get("date") or "")[:10] + " " + (r.get("title") or "")[:30], fill=(170,170,170))
    sheet.save(f"{D}/sheet_{k}.jpg", quality=80); print(k, sum(map(len,res)), "->", len(ok), flush=True)
    json.dump(meta, open(MP, "w", encoding="utf-8"), indent=1); time.sleep(0.8)
