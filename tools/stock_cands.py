"""Candidates for every pending S (stock video) / P (photo) asset in public/data/slot_map.json.
ONE query at a time, cached in out/allison-mack/cands/cands.json (re-run continues where it stopped).
S: Pexels videos (landscape, >= 1920 wide, long enough for the slot + 1 s), Pixabay if Pexels has < 4.
P: Wikimedia Commons (licence metadata) then DuckDuckGo images. Real photos only.
Sheets: out/allison-mack/cands/<uid>.jpg (S: 6 candidates x 3 frames; P: 8 thumbnails), numbered.
Usage: python tools/stock_cands.py [max_queries]
"""
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out", "allison-mack", "cands")
os.makedirs(OUT, exist_ok=True)
MP = os.path.join(OUT, "cands.json")
UA = {"User-Agent": "Mozilla/5.0"}
BAD = ("alamy", "shutterstock", "gettyimages", "istockphoto", "dreamstime", "depositphotos", "123rf", "stock.adobe",
       "vecteezy", "bigstock", "pinimg", "ytimg", "redbubble", "etsy", "ebay", "fineartamerica", "wireimage")


def font(n):
    try:
        return ImageFont.truetype("arialbd.ttf", n)
    except OSError:
        return ImageFont.load_default()


def get_json(u, headers=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={**UA, **(headers or {})}), timeout=30))


def img(u, minw=60):
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20).read()
        im = Image.open(io.BytesIO(b))
        im.load()
        im = im.convert("RGB")
        return im if im.width >= minw else None
    except Exception:  # noqa: BLE001
        return None


def pexels(q, need):
    d = get_json("https://api.pexels.com/videos/search?" + urllib.parse.urlencode(
        {"query": q, "per_page": 20, "orientation": "landscape"}), {"Authorization": os.environ["PEXELS_API_KEY"]})
    out = []
    for v in d.get("videos", []):
        hd = [f for f in v["video_files"] if (f.get("width") or 0) >= 1920 and f.get("file_type") == "video/mp4"]
        if not hd or v["duration"] < need:
            continue
        pics = [p["picture"] for p in v.get("video_pictures", [])]
        if len(pics) >= 3:
            pics = [pics[1], pics[len(pics) // 2], pics[-2]]
        f = min(hd, key=lambda f: abs((f.get("width") or 0) - 1920))
        out.append({"src": "pexels", "id": v["id"], "page": v["url"], "dur": v["duration"], "credit": v["user"]["name"],
                    "credit_url": v["user"]["url"], "file": f["link"], "w": f["width"], "h": f["height"], "pics": pics})
    return out


def pixabay(q, need):
    d = get_json("https://pixabay.com/api/videos/?" + urllib.parse.urlencode(
        {"key": os.environ["PIXABAY_API_KEY"], "q": q, "per_page": 20, "safesearch": "true"}))
    out = []
    for v in d.get("hits", []):
        f = v["videos"].get("large") or {}
        if (f.get("width") or 0) < 1920 or v["duration"] < need:
            continue
        thumb = f.get("thumbnail") or v["videos"].get("medium", {}).get("thumbnail")
        out.append({"src": "pixabay", "id": v["id"], "page": v["pageURL"], "dur": v["duration"], "credit": v["user"],
                    "credit_url": f"https://pixabay.com/users/{v['user']}-{v['user_id']}/", "file": f["url"],
                    "w": f["width"], "h": f["height"], "pics": [thumb] if thumb else []})
    return out


def strip(s):
    import html
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def commons(q):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(
        action="query", format="json", generator="search", gsrnamespace=6, gsrsearch=q, gsrlimit=12,
        prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=480))
    try:
        j = get_json(u, {"User-Agent": "SlotReviewImageFetcher/1.0 (video research; python-urllib)"})
    except Exception as e:  # noqa: BLE001
        print("  commons fail", e)
        return []
    out = []
    for p in sorted(j.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {})
        if not re.search(r"\.(jpe?g|png|webp)$", p["title"], re.I) or max(ii.get("width") or 0, ii.get("height") or 0) < 900:
            continue
        out.append({"src": "commons", "thumb": ii.get("thumburl"), "full": ii.get("url"), "w": ii.get("width"),
                    "h": ii.get("height"), "page": ii.get("descriptionurl"), "title": p["title"][5:],
                    "licence": strip(em.get("LicenseShortName", {}).get("value")),
                    "credit": strip(em.get("Artist", {}).get("value"))[:80]})
    return out


def ddg(q):
    from ddgs import DDGS
    for a in range(3):
        try:
            res = DDGS().images(q, max_results=25)
            break
        except Exception as e:  # noqa: BLE001
            print("  ddg retry", e)
            time.sleep(4 * (a + 1))
    else:
        return []
    out = []
    for r in res:
        if any(b in (r.get("image", "") + r.get("url", "")).lower() for b in BAD):
            continue
        if max(int(r.get("width") or 0), int(r.get("height") or 0)) < 800:
            continue
        out.append({"src": "web", "thumb": r["thumbnail"], "full": r["image"], "w": int(r.get("width") or 0),
                    "h": int(r.get("height") or 0), "page": r.get("url"), "title": r.get("title", "")[:90],
                    "licence": "unknown (news/web)", "credit": urllib.parse.urlparse(r.get("url", "")).netloc})
    return out


def sheet_video(uid, q, cands, path):
    W, H, L = 300, 169, 60
    n = len(cands)
    im = Image.new("RGB", (L + 3 * (W + 4), 34 + max(1, n) * (H + 6)), (14, 17, 23))
    d = ImageDraw.Draw(im)
    d.text((6, 8), f"{uid}  STOCK  \"{q}\"", fill=(240, 240, 240), font=font(18))
    for i, c in enumerate(cands):
        y = 34 + i * (H + 6)
        d.text((6, y + 4), str(i), fill=(255, 220, 0), font=font(26))
        d.text((6, y + 40), f"{c['dur']}s", fill=(200, 200, 200), font=font(14))
        d.text((6, y + 58), c["src"][:3], fill=(150, 150, 150), font=font(14))
        for j, u in enumerate(c["pics"][:3]):
            t = img(u)
            if t:
                t.thumbnail((W, H))
                im.paste(t, (L + j * (W + 4), y))
    im.save(path, quality=80)


def sheet_photo(uid, q, cands, path):
    W, H, C = 360, 240, 4
    n = len(cands)
    rows = max(1, (n + C - 1) // C)
    im = Image.new("RGB", (C * (W + 6), 34 + rows * (H + 40)), (14, 17, 23))
    d = ImageDraw.Draw(im)
    d.text((6, 8), f"{uid}  PHOTO  \"{q}\"", fill=(240, 240, 240), font=font(18))
    for i, c in enumerate(cands):
        x, y = (i % C) * (W + 6), 34 + (i // C) * (H + 40)
        t = img(c["thumb"])
        if t:
            t.thumbnail((W, H))
            im.paste(t, (x, y))
        d.text((x + 4, y + 4), str(i), fill=(255, 220, 0), font=font(26))
        d.text((x + 2, y + H + 2), f"{c['src']} {c['w']}x{c['h']} {c['licence'][:18]}", fill=(210, 210, 210), font=font(13))
        d.text((x + 2, y + H + 19), (c.get("title") or "")[:48], fill=(150, 150, 150), font=font(12))
    im.save(path, quality=80)


def requery(uid, kind, q):
    """Replace one asset's candidates with a new query (kind S or P), e.g. when no candidate fits."""
    meta = json.load(open(MP, encoding="utf-8"))
    dur = meta[uid]["dur"]
    print(f"[{uid}] {kind} \"{q}\" (requery)", flush=True)
    if kind == "S":
        c = pexels(q, dur + 1.0)
        if len(c) < 4:
            c += pixabay(q, dur + 1.0)
        c = c[:6]
        sheet_video(uid, q, c, os.path.join(OUT, f"{uid}.jpg"))
    else:
        c = (commons(q) + ddg(q))[:8]
        sheet_photo(uid, q, c, os.path.join(OUT, f"{uid}.jpg"))
    meta[uid].update({"kind": kind, "query": q, "cands": c, "requery_of": meta[uid].get("requery_of") or meta[uid]["query"]})
    json.dump(meta, open(MP, "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    print(f"  {len(c)} candidates", flush=True)


def main():
    if len(sys.argv) == 5 and sys.argv[1] == "--requery":
        return requery(sys.argv[2], sys.argv[3], sys.argv[4])
    lim = int(sys.argv[1]) if len(sys.argv) > 1 else 999
    sm = json.load(open(os.path.join(ROOT, "public", "data", "slot_map.json"), encoding="utf-8"))
    meta = json.load(open(MP, encoding="utf-8")) if os.path.exists(MP) else {}
    todo = [a for a in sm["assets"] if a["kind"] in "SP" and a["uid"] not in meta]
    for a in todo[:lim]:
        q, uid = a["query"], a["uid"]
        print(f"[{uid}] {a['kind']} \"{q}\" ({a['dur']:.1f}s)", flush=True)
        if a["kind"] == "S":
            need = a["dur"] + 1.0
            c = pexels(q, need)
            if len(c) < 4:
                c += pixabay(q, need)
            c = c[:6]
            sheet_video(uid, q, c, os.path.join(OUT, f"{uid}.jpg"))
        else:
            c = (commons(q) + ddg(q))[:8]
            sheet_photo(uid, q, c, os.path.join(OUT, f"{uid}.jpg"))
        meta[uid] = {"kind": a["kind"], "query": q, "dur": a["dur"], "cands": c}
        json.dump(meta, open(MP, "w", encoding="utf-8"), indent=0, ensure_ascii=False)
        print(f"  {len(c)} candidates", flush=True)
    left = len([a for a in sm["assets"] if a["kind"] in "SP" and a["uid"] not in meta])
    print(f"done this run; {left} queries left")


if __name__ == "__main__":
    main()
