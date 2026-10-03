"""Forget images/clips whose files you deleted from public/assets/.

Review the downloaded media, delete anything unsuitable (wrong subject,
watermarks, AI images), then run this so the render skips it.

Usage:
    python prune_media.py scenes.json
"""
import argparse
import json
import os
import sys


def main():
    parser = argparse.ArgumentParser(description="Drop media entries whose files are gone.")
    parser.add_argument("scenes", help="scenes.json to clean up (edited in place)")
    args = parser.parse_args()

    with open(args.scenes, encoding="utf-8") as f:
        data = json.load(f)

    removed = 0
    for scene in data["scenes"]:
        for key in ("image_files", "clip_files"):
            kept = [m for m in scene.get(key, []) if os.path.exists(os.path.join("public", m["file"]))]
            for m in scene.get(key, []):
                if m not in kept:
                    print(f"  scene {scene['index']}: removed {m['file']}")
            removed += len(scene.get(key, [])) - len(kept)
            scene[key] = kept
        if not scene.get("image_files") and not scene.get("clip_files"):
            print(f"  warning: scene {scene['index']} '{scene['title']}' now has no media "
                  f"(it will show a text background)", file=sys.stderr)

    with open(args.scenes, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Removed {removed} missing file(s) from {args.scenes}")


if __name__ == "__main__":
    main()
