"""Download the [CLIP] sections of each scene with yt-dlp.

Only the requested time range is downloaded, and cuts are re-encoded at the
exact timestamps (not the nearest keyframe). Clips are saved as 1080p-max MP4s
to public/assets/scene-NN/clip-NN.mp4 and recorded in each scene's
"clip_files" list. Requires ffmpeg on PATH.

Usage:
    python clip_download.py scenes.json [-o out.json] [--cookies-from-browser chrome]
"""
import argparse
import json
import os
import sys

import yt_dlp
from yt_dlp.utils import DownloadError, download_range_func

ASSETS_DIR = os.path.join("public", "assets")
FORMAT = (
    "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]"
    "/bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
)


def download_clip(clip, path, cookies_browser=None):
    start, end = clip["start_ms"] / 1000, clip["end_ms"] / 1000
    opts = {
        "format": FORMAT,
        "outtmpl": path.removesuffix(".mp4") + ".%(ext)s",
        "merge_output_format": "mp4",
        "download_ranges": download_range_func(None, [(start, end)]),
        "force_keyframes_at_cuts": True,  # frame-accurate cuts
        "noplaylist": True,
        "quiet": True,
        "noprogress": True,
        "no_warnings": True,
        "overwrites": True,
    }
    if cookies_browser:
        opts["cookiesfrombrowser"] = (cookies_browser,)
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(clip["url"], download=True)
    return info


def main():
    parser = argparse.ArgumentParser(description="Download scene clips with yt-dlp.")
    parser.add_argument("scenes", help="scenes.json from parse_script.py")
    parser.add_argument("-o", "--output", help="Output path (default: overwrite scenes file)")
    parser.add_argument("--cookies-from-browser", metavar="BROWSER",
                        help="Use your browser's YouTube login if YouTube asks to sign in")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    try:
        with open(args.scenes, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    total = failed = 0
    for scene in data["scenes"]:
        scene["clip_files"] = []
        for n, clip in enumerate(scene["clips"], 1):
            rel = f"assets/scene-{scene['index']:02d}/clip-{n:02d}.mp4"  # relative to public/
            path = os.path.join("public", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            print(f"  #{scene['index']} {clip['url']} "
                  f"{clip['start_ms'] / 1000:.2f}s-{clip['end_ms'] / 1000:.2f}s")
            try:
                info = download_clip(clip, path, args.cookies_from_browser)
            except DownloadError as e:
                failed += 1
                print(f"    FAILED: {e}", file=sys.stderr)
                continue
            if not os.path.exists(path):
                failed += 1
                print(f"    FAILED: yt-dlp finished but {path} is missing", file=sys.stderr)
                continue
            total += 1
            scene["clip_files"].append({
                **clip,
                "file": rel,
                "title": info.get("title"),
                "channel": info.get("channel") or info.get("uploader"),
                "source_page": info.get("webpage_url"),
                "license": info.get("license"),
            })
            print(f"    saved {path} ({info.get('title')})")

    output = args.output or args.scenes
    with open(output, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Downloaded {total} clip(s), {failed} failed; wrote {output}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
