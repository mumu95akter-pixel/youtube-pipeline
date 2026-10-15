"""Freesound (CC0 / CC-BY only) effects for the Senpai roundup -> public/assets/roundup/sfx/*.mp3
and out/roundup-sfx.json (file, title, author, license, source_page).

The shared whoosh / ding / cash / cheer / drone sounds are reused from assets/langley/sfx."""
import json
import os

import sfx

sfx.SFX_DIR = "assets/roundup/sfx"
WANT = [
    ("chirp", "bird chirp single songbird tweet", "[0.3 TO 3]"),
    ("shutter", "camera shutter click photo", "[0.2 TO 2]"),
    ("paper", "paper shuffle rustle documents", "[0.5 TO 4]"),
    ("xmark", "error buzzer wrong answer", "[0.2 TO 2]"),
    ("timessquare", "times square new york city ambience crowd", "[10 TO 90]"),
    ("murmur", "soft crowd murmur ambience", "[10 TO 90]"),
    ("wind", "soft wind gentle breeze ambience", "[10 TO 90]"),
    ("songbirds", "birds chirping morning countryside ambience", "[10 TO 90]"),
    ("piano", "single soft piano note", "[1 TO 7]"),
    ("glitch", "digital glitch static short", "[0.3 TO 2.5]"),
    ("stamp", "rubber stamp thud", "[0.2 TO 2]"),
    ("typing", "typewriter keys typing", "[1 TO 8]"),
]
key = os.environ["FREESOUND_API_KEY"]
used, credits = set(), {}
for name, q, dur in WANT:
    got = sfx.fetch(q, dur, key, 1, name, used)
    if got:
        credits[name] = got[0]
os.makedirs("out", exist_ok=True)
json.dump(credits, open("out/roundup-sfx.json", "w"), indent=1)
print("missing:", [n for n, _, _ in WANT if n not in credits])
