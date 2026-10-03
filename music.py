"""Add a background music track to scenes.json.

YouTube Audio Library has no API, so download a track by hand
(studio.youtube.com -> Audio Library -> genre "Cinematic", mood "Dark"),
save it inside public/audio/, and run this.

Usage:
    python music.py scenes.json public/audio/music.mp3 [--title "Track name by Artist"]
"""
import argparse
import json
import os
import sys

import librosa


def main():
    parser = argparse.ArgumentParser(description="Attach a music track to scenes.json.")
    parser.add_argument("scenes", help="scenes.json (after voice_sync.py)")
    parser.add_argument("music", help="Music file inside public/")
    parser.add_argument("--title", help="Track name and artist, for credits")
    args = parser.parse_args()

    rel = os.path.relpath(os.path.abspath(args.music), os.path.abspath("public"))
    if rel.startswith("..") or not os.path.exists(args.music):
        print("Error: the music file must exist inside public/ (e.g. public/audio/)", file=sys.stderr)
        sys.exit(1)

    with open(args.scenes, encoding="utf-8") as f:
        data = json.load(f)
    duration_ms = int(round(librosa.get_duration(path=args.music) * 1000))
    data["music"] = {"file": rel.replace(os.sep, "/"), "duration_ms": duration_ms,
                     "title": args.title or os.path.basename(args.music)}
    with open(args.scenes, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    video_ms = data.get("audio", {}).get("duration_ms", 0)
    loop = " (it will loop)" if duration_ms < video_ms else ""
    print(f"Music: {duration_ms / 1000:.0f}s for a {video_ms / 1000:.0f}s video{loop}; "
          f"wrote {args.scenes}")


if __name__ == "__main__":
    main()
