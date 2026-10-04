"""Download Pexels stock video for each scene's [STOCK] queries.

Needs a free API key from https://www.pexels.com/api/ in the PEXELS_API_KEY
environment variable. Clips are trimmed to MAX_SECONDS, muted, saved to
public/assets/scene-NN/stock-NN.mp4 and added to each scene's "clip_files".
Pexels videos are free to use commercially; credit is appreciated.

Usage:
    python stock_video.py scenes.json [-o out.json] [--only 3,18] [--assets-dir assets]
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request

API = "https://api.pexels.com/videos/search"
MAX_SECONDS = 15
MIN_SECONDS = 4


def search(query, key):
    params = urllib.parse.urlencode(
        {"query": query, "orientation": "landscape", "size": "medium", "per_page": 15})
    req = urllib.request.Request(f"{API}?{params}", headers={
        "Authorization": key, "User-Agent": "youtube-pipeline"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)["videos"]


def best_file(video):
    """The 1080p (or closest below) MP4 rendition of a Pexels video."""
    files = [f for f in video["video_files"]
             if f.get("file_type") == "video/mp4" and f.get("height") and f["width"] > f["height"]]
    fitting = [f for f in files if f["height"] <= 1080]
    if not fitting:
        return None
    return max(fitting, key=lambda f: f["height"])


def download(url, path):
    tmp = path + ".part.mp4"
    req = urllib.request.Request(url, headers={"User-Agent": "youtube-pipeline"})
    with urllib.request.urlopen(req, timeout=60) as resp, open(tmp, "wb") as f:
        while chunk := resp.read(1 << 20):
            f.write(chunk)
    # Trim and drop the audio track without re-encoding
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-t", str(MAX_SECONDS),
                    "-an", "-c:v", "copy", path], check=True)
    os.remove(tmp)


def main():
    parser = argparse.ArgumentParser(description="Download Pexels stock video per scene.")
    parser.add_argument("scenes", help="scenes.json from parse_script.py")
    parser.add_argument("-o", "--output", help="Output path (default: overwrite scenes file)")
    parser.add_argument("--only", help="Comma-separated scene numbers to (re)fetch")
    parser.add_argument("--assets-dir", default="assets",
                        help="Media folder inside public/ (default: assets)")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    only = {int(n) for n in args.only.split(",")} if args.only else None

    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        print("Error: set PEXELS_API_KEY (free key: https://www.pexels.com/api/)", file=sys.stderr)
        sys.exit(1)

    with open(args.scenes, encoding="utf-8") as f:
        data = json.load(f)

    # Don't pick a video another scene already uses
    used = {int(c["url"].rstrip("/").rsplit("-", 1)[-1]) for s in data["scenes"]
            for c in s.get("clip_files", []) if c.get("source") == "pexels"}
    total, missed = 0, []
    for scene in data["scenes"]:
        if only and scene["index"] not in only:
            continue
        # Keep YouTube clips from clip_download.py; replace earlier stock picks
        scene["clip_files"] = [c for c in scene.get("clip_files", []) if c.get("source") != "pexels"]
        for n, query in enumerate(scene.get("stock_queries", []), 1):
            try:
                videos = search(query, key)
            except Exception as e:
                print(f"  #{scene['index']} '{query}': search failed ({e})", file=sys.stderr)
                missed.append(query)
                continue
            pick = next((v for v in videos if v["id"] not in used
                         and v["duration"] >= MIN_SECONDS and best_file(v)), None)
            if not pick:
                print(f"  #{scene['index']} '{query}': no suitable video")
                missed.append(query)
                continue

            used.add(pick["id"])
            rel = f"{args.assets_dir.strip('/')}/scene-{scene['index']:02d}/stock-{n:02d}.mp4"
            path = os.path.join("public", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            rendition = best_file(pick)
            try:
                download(rendition["link"], path)
            except Exception as e:
                print(f"  #{scene['index']} '{query}': download failed ({e})", file=sys.stderr)
                missed.append(query)
                continue

            seconds = min(pick["duration"], MAX_SECONDS)
            scene["clip_files"].append({
                "source": "pexels",
                "file": rel,
                "url": pick["url"],
                "start_ms": 0,
                "end_ms": seconds * 1000,
                "title": f"Pexels video {pick['id']} ('{query}')",
                "channel": pick["user"]["name"],
                "source_page": pick["url"],
                "license": "Pexels License",
            })
            total += 1
            print(f"  #{scene['index']} '{query}': {rendition['width']}x{rendition['height']}, "
                  f"{seconds}s by {pick['user']['name']}")

    output = args.output or args.scenes
    with open(output, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Downloaded {total} stock clips, {len(missed)} missed; wrote {output}")


if __name__ == "__main__":
    main()
