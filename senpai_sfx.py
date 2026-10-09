"""Fetch the Senpai intro's named sound effects from Freesound (CC0 / CC-BY only).

Usage: python senpai_sfx.py out/senpai.json [--assets-dir assets/senpai]
Adds data["sfx"][name] = [sound] for each name below.
"""
import argparse
import json
import os
import sys

import sfx

WANTED = {
    "shutter": ("camera shutter burst", "[1 TO 8]"),
    "whoosh": ("whoosh swoosh transition", "[0.2 TO 2]"),
    "crowd": ("crowd murmur paparazzi", "[3 TO 15]"),
    "bass": ("deep bass hit impact", "[0.5 TO 5]"),
    "sparkle": ("magic sparkle shimmer", "[0.5 TO 4]"),
    "cheer": ("crowd cheer applause short", "[1 TO 6]"),
    "pageflip": ("page flip paper", "[0.2 TO 3]"),
    "ping": ("notification ping", "[0.2 TO 3]"),
    "mystery": ("soft mysterious chime note", "[1 TO 6]"),
    "drop": ("bass drop", "[1 TO 8]"),
    "celebrate": ("party horn celebration", "[1 TO 8]"),
    "bell": ("notification bell ding", "[0.3 TO 4]"),
}

ap = argparse.ArgumentParser()
ap.add_argument("scenes")
ap.add_argument("--assets-dir", default="assets")
a = ap.parse_args()
sfx.SFX_DIR = f"{a.assets_dir.strip('/')}/sfx"
key = os.environ["FREESOUND_API_KEY"]
data = json.load(open(a.scenes, encoding="utf-8"))
used = set()
data["sfx"] = {n: sfx.fetch(q, d, key, 1, n, used) for n, (q, d) in WANTED.items()}
json.dump(data, open(a.scenes, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print({n: len(v) for n, v in data["sfx"].items()})
