"""Search DuckDuckGo for images for each scene and download them.

Images are saved to public/assets/scene-NN/ (so Remotion can load them with
staticFile) and every scene gets an "image_files" list recording the file,
search query, and original source page - check sources before publishing.

Usage:
    python image_search.py scenes.json [-o out.json] [--per-scene 3] [--assets-dir assets]
                           [--only 3,18]
                           [--license any|public|share|modify|commercial]
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
import urllib.request
from urllib.parse import urlparse

from ddgs import DDGS
from ddgs.exceptions import DDGSException

from parse_script import STOPWORDS

ASSETS = "assets"  # media folder inside public/; --assets-dir changes it
MIN_WIDTH = 800
MIN_HEIGHT = 600
MAX_BYTES = 15 * 1024 * 1024
RESULTS_PER_QUERY = 15
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"

# Stock sites whose search-result images are watermarked previews
WATERMARKED_DOMAINS = (
    "alamy.com", "shutterstock.com", "gettyimages.", "istockphoto.com",
    "dreamstime.com", "depositphotos.com", "123rf.com", "sciencephoto.com",
    "stock.adobe.com", "bigstockphoto.com", "agefotostock.com", "pond5.com",
)
# Logos/graphics look bad full-screen; AI images shouldn't pass as real photos
REJECT_WORDS = (
    "logo", "icon", "clipart", "clip-art", "vector", "infographic", "cartoon",
    "ai-generated", "ai generated", "ai_generated", "midjourney", "dall-e", "dalle",
    "stable-diffusion", "gemini_generated", "generated_image",
    "youtube.com", "ytimg", "thumbnail", "maxresdefault",  # YouTube thumbnail layouts
)
LICENSES = {"any": None, "public": "Public", "share": "Share",
            "modify": "Modify", "commercial": "ModifyCommercially"}
MAGIC = {b"\xff\xd8\xff": ".jpg", b"\x89PNG": ".png", b"RIFF": ".webp", b"GIF8": ".gif"}


def search(ddgs, query, license_image):
    kwargs = {"max_results": RESULTS_PER_QUERY, "safesearch": "moderate"}
    if license_image:
        kwargs["license_image"] = license_image
    for attempt in range(3):
        try:
            return ddgs.images(query, **kwargs)
        except DDGSException as e:
            wait = 2 ** (attempt + 1)
            print(f"    search failed ({e}), retrying in {wait}s", file=sys.stderr)
            time.sleep(wait)
    return []


LOOSE = False  # --loose: long, descriptive queries only need 1/3 of their words


def is_relevant(result, query):
    """Search engines pad results with junk; require the query words to appear
    in the result's title or URLs (all words for short queries, 2/3 for long)."""
    words = [w for w in re.findall(r"[a-z0-9]+", query.lower()) if w not in STOPWORDS]
    if not words:
        return True
    haystack = " ".join(
        result.get(k) or "" for k in ("title", "url", "image")).lower()
    hits = sum(w in haystack for w in words)
    share = 1 / 3 if LOOSE else 2 / 3
    return hits >= (len(words) if len(words) <= 2 else max(2, math.ceil(len(words) * share)))


def is_usable(result, query):
    host = urlparse(result.get("image", "")).netloc + urlparse(result.get("url", "")).netloc
    if any(d in host for d in WATERMARKED_DOMAINS):
        return False
    text = " ".join(result.get(k) or "" for k in ("title", "url", "image")).lower()
    if any(w in text for w in REJECT_WORDS):
        return False
    try:
        width, height = int(result.get("width", 0)), int(result.get("height", 0))
    except ValueError:
        return False
    # Landscape images big enough for 1080p fit 16:9 video best
    return width >= MIN_WIDTH and height >= MIN_HEIGHT and width >= height and is_relevant(result, query)


def download(url, referer=None):
    """Return (bytes, extension) or None if not a valid image."""
    headers = {"User-Agent": USER_AGENT}
    if referer:
        headers["Referer"] = referer  # some news sites block hotlinking without it
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = resp.read(MAX_BYTES + 1)
    except Exception:
        return None
    if len(data) > MAX_BYTES:
        return None
    for magic, ext in MAGIC.items():
        if data.startswith(magic) and (ext != ".webp" or data[8:12] == b"WEBP"):
            return data, ext
    return None


def fetch_scene_images(ddgs, scene, per_scene, license_image, seen_hashes):
    folder = os.path.join("public", ASSETS, f"scene-{scene['index']:02d}")
    saved = []
    # Scenes using stock video or clips only get images they asked for
    queries = scene["image_queries"]
    if not queries and not (scene.get("stock_queries") or scene.get("clips")):
        queries = scene["keywords"][:1]

    # Interleave results so each query contributes before any gets a second pick
    pools = []
    for query in queries:
        results = [r for r in search(ddgs, query, license_image) if is_usable(r, query)]
        print(f"    '{query}': {len(results)} usable results")
        pools.append([(query, r) for r in results])
        time.sleep(1)  # be gentle with DuckDuckGo
    candidates = [c for group in zip_longest_flat(pools) for c in group]

    # Prefer images not used elsewhere in the video, but reuse one (e.g. the
    # same suspect sketch) rather than leave the scene empty
    picked, reused, scene_hashes = [], [], set()
    for query, result in candidates:
        if len(picked) >= per_scene:
            break
        got = download(result["image"], referer=result.get("url"))
        if not got:
            continue
        digest = hashlib.sha1(got[0]).hexdigest()
        if digest in scene_hashes:
            continue
        scene_hashes.add(digest)
        (reused if digest in seen_hashes else picked).append((query, result, got))
    picked += reused[: per_scene - len(picked)]

    for query, result, (data, ext) in picked:
        seen_hashes.add(hashlib.sha1(data).hexdigest())
        os.makedirs(folder, exist_ok=True)
        name = next_name(folder, ext)
        with open(os.path.join(folder, name), "wb") as f:
            f.write(data)
        saved.append({
            "file": f"{ASSETS}/scene-{scene['index']:02d}/{name}",  # relative to public/
            "query": query,
            "title": result.get("title"),
            "source_page": result.get("url"),
            "image_url": result["image"],
            "width": int(result["width"]),
            "height": int(result["height"]),
        })
    return saved


def next_name(folder, ext):
    """First free img-NN name, so re-fetching never overwrites kept images."""
    taken = {os.path.splitext(f)[0] for f in os.listdir(folder)}
    n = 1
    while f"img-{n:02d}" in taken:
        n += 1
    return f"img-{n:02d}{ext}"


def file_hash(path):
    with open(path, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()


def zip_longest_flat(pools):
    """[[a1,a2],[b1]] -> [[a1,b1],[a2]]"""
    longest = max((len(p) for p in pools), default=0)
    return [[p[i] for p in pools if i < len(p)] for i in range(longest)]


def main():
    parser = argparse.ArgumentParser(description="Download scene images from DuckDuckGo.")
    parser.add_argument("scenes", help="scenes.json from parse_script.py / beat_sync.py")
    parser.add_argument("-o", "--output", help="Output path (default: overwrite scenes file)")
    parser.add_argument("--per-scene", type=int, default=3, help="Images per scene (default 3)")
    parser.add_argument("--license", choices=LICENSES, default="any",
                        help="Only images with this license (default: any)")
    parser.add_argument("--assets-dir", default="assets",
                        help="Media folder inside public/ (default: assets)")
    parser.add_argument("--loose", action="store_true",
                        help="Accept results matching 1/3 of the query words (for long queries)")
    parser.add_argument("--only", help="Comma-separated scene numbers: add up to --per-scene "
                                       "new images to these, keeping their existing ones")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252
    global ASSETS, LOOSE
    ASSETS = args.assets_dir.strip("/")
    LOOSE = args.loose

    try:
        with open(args.scenes, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    only = {int(n) for n in args.only.split(",")} if args.only else None
    ddgs, seen, total = DDGS(), set(), 0
    if only:  # don't pick images other scenes (or the kept ones) already show
        seen = {file_hash(os.path.join("public", i["file"])) for s in data["scenes"]
                for i in s.get("image_files", []) if os.path.exists(os.path.join("public", i["file"]))}
    for scene in data["scenes"]:
        if only and scene["index"] not in only:
            continue
        print(f"  #{scene['index']} {scene['title']}")
        found = fetch_scene_images(ddgs, scene, args.per_scene, LICENSES[args.license], seen)
        scene["image_files"] = (scene.get("image_files", []) if only else []) + found
        total += len(found)
        if len(found) < args.per_scene:
            print(f"    only got {len(found)}/{args.per_scene} images "
                  f"- try adding [IMAGE: ...] tags")

    output = args.output or args.scenes
    with open(output, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Downloaded {total} images to public/{ASSETS}/, wrote {output}")


if __name__ == "__main__":
    main()
