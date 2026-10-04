"""Download sound effects from Freesound for each scene.

- Each scene's [SFX: ...] queries become ambience/effect layers.
- Zoom cuts get a cinematic hit/sting; [FX: alert] scenes get an alarm.

Only CC0 and CC-BY sounds are used (no non-commercial licences), so they are
safe for monetised videos; CC-BY sounds are listed in credits.txt.
Needs a free API key from https://freesound.org/apiv2/apply in the
FREESOUND_API_KEY environment variable.

Usage:
    python sfx.py scenes.json [-o out.json] [--assets-dir assets]
"""
import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

API = "https://freesound.org/apiv2/search/text/"
SFX_DIR = "assets/sfx"  # inside public/; --assets-dir changes it
LICENSE_FILTER = 'license:("Creative Commons 0" OR "Attribution")'
FIELDS = "id,name,username,license,previews,duration,url"

# Shared sounds: (key, query, duration range in seconds, how many variants)
SHARED = [
    ("sting", "cinematic hit impact", "[0.5 TO 6]", 3),
    ("alert", "warning alarm beeping", "[1 TO 10]", 1),
]
SCENE_DURATION = "[2 TO 120]"


def search(query, duration, key, count):
    params = urllib.parse.urlencode({
        "query": query,
        "filter": f"duration:{duration} {LICENSE_FILTER}",
        "fields": FIELDS,
        "sort": "rating_desc",
        "page_size": max(count * 3, 5),
    })
    req = urllib.request.Request(f"{API}?{params}", headers={
        "Authorization": f"Token {key}", "User-Agent": "youtube-pipeline"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)["results"]


def download(sound, name):
    os.makedirs(os.path.join("public", SFX_DIR), exist_ok=True)
    path = os.path.join("public", SFX_DIR, f"{name}.mp3")
    url = sound["previews"]["preview-hq-mp3"]  # previews need no OAuth
    req = urllib.request.Request(url, headers={"User-Agent": "youtube-pipeline"})
    with urllib.request.urlopen(req, timeout=30) as resp, open(path, "wb") as f:
        f.write(resp.read())
    return {
        "file": f"{SFX_DIR}/{name}.mp3",  # relative to public/
        "title": sound["name"],
        "author": sound["username"],
        "license": sound["license"],
        "source_page": sound["url"],
        "duration_ms": int(sound["duration"] * 1000),
    }


def fetch(query, duration, key, count, name, used):
    try:
        results = search(query, duration, key, count)
    except Exception as e:
        print(f"  '{query}': search failed ({e})", file=sys.stderr)
        return []
    picks = [r for r in results if r["id"] not in used][:count]
    files = []
    for n, sound in enumerate(picks, 1):
        try:
            files.append(download(sound, f"{name}-{n}" if count > 1 else name))
            used.add(sound["id"])
        except Exception as e:
            print(f"  '{query}': download failed ({e})", file=sys.stderr)
        time.sleep(0.3)
    print(f"  '{query}': {len(files)} sound(s)" + (f" - {files[0]['title']}" if files else ""))
    return files


def main():
    parser = argparse.ArgumentParser(description="Download Freesound effects per scene.")
    parser.add_argument("scenes", help="scenes.json from parse_script.py")
    parser.add_argument("-o", "--output", help="Output path (default: overwrite scenes file)")
    parser.add_argument("--assets-dir", default="assets",
                        help="Media folder inside public/ (default: assets)")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    global SFX_DIR
    SFX_DIR = f"{args.assets_dir.strip('/')}/sfx"

    key = os.environ.get("FREESOUND_API_KEY")
    if not key:
        print("Error: set FREESOUND_API_KEY (free key: https://freesound.org/apiv2/apply)",
              file=sys.stderr)
        sys.exit(1)

    with open(args.scenes, encoding="utf-8") as f:
        data = json.load(f)

    used, cache = set(), {}
    data["sfx"] = {name: fetch(q, dur, key, n, name, used) for name, q, dur, n in SHARED}

    for scene in data["scenes"]:
        scene["sfx_files"] = []
        for query in scene.get("sfx_queries", []):
            if query not in cache:  # same query in several scenes -> same sound
                slug = "".join(c if c.isalnum() else "-" for c in query.lower()).strip("-")
                found = fetch(query, SCENE_DURATION, key, 1, f"scene-{slug}", used)
                cache[query] = found[0] if found else None
            if cache[query]:
                scene["sfx_files"].append({**cache[query], "query": query})

    output = args.output or args.scenes
    with open(output, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    total = sum(len(s["sfx_files"]) for s in data["scenes"])
    print(f"{total} scene sounds, {len(data['sfx']['sting'])} stings, "
          f"{len(data['sfx']['alert'])} alert; wrote {output}")


if __name__ == "__main__":
    main()
