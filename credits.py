"""List the source of every image and clip used, for the video description.

Usage:
    python credits.py scenes.json [-o credits.txt]
"""
import argparse
import json
import sys


def build_credits(data):
    lines = [f"Sources for: {data.get('title') or 'Untitled'}", ""]
    for scene in data["scenes"]:
        items = [f"  Image: {i['title']} - {i['source_page']}" for i in scene.get("image_files", [])]
        items += [f"  Clip: {c['title']} ({c['channel']}) - {c['source_page']}"
                  f" [{c['start_ms'] / 1000:.0f}s-{c['end_ms'] / 1000:.0f}s]"
                  for c in scene.get("clip_files", [])]
        if items:
            lines.append(f"Scene {scene['index']}: {scene['title']}")
            lines += items
            lines.append("")

    # Freesound CC-BY sounds must be credited; CC0 listed as a courtesy
    sounds = {s["file"]: s for s in (
        [x for group in data.get("sfx", {}).values() for x in group]
        + [x for scene in data["scenes"] for x in scene.get("sfx_files", [])])}
    if sounds:
        lines.append("Sound effects (freesound.org):")
        lines += [f"  {s['title']} by {s['author']} - {s['license']} - {s['source_page']}"
                  for s in sounds.values()]
        lines.append("")
    if data.get("music"):
        lines.append(f"Music: {data['music']['title']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Write a credits list from scenes.json.")
    parser.add_argument("scenes", help="scenes.json after image_search / clip_download")
    parser.add_argument("-o", "--output", help="Optional path to write the credits")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    with open(args.scenes, encoding="utf-8") as f:
        text = build_credits(json.load(f))
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
    print(text)


if __name__ == "__main__":
    main()
