"""Freesound (CC0 / CC-BY only) for the Stewart tribute -> public/assets/stewart/sfx/*.mp3 + out/stewart/sfx.json"""
import json, os
import sfx
sfx.SFX_DIR = "assets/stewart/sfx"
WANT = [
    ("theatre", "theatre audience room tone murmur before show", "[10 TO 90]"),
    ("starship", "spaceship interior hum low ambience", "[10 TO 90]"),
    ("nyc", "new york city street ambience traffic", "[10 TO 90]"),
    ("paper", "paper rustle page turn", "[0.5 TO 4]"),
    ("whoosh", "soft whoosh transition gentle", "[0.3 TO 2.5]"),
    ("applause", "applause audience clapping theatre", "[3 TO 15]"),
]
key = os.environ["FREESOUND_API_KEY"]
used, credits = set(), {}
for name, q, dur in WANT:
    got = sfx.fetch(q, dur, key, 1, name, used)
    if got: credits[name] = got[0]
os.makedirs("out/stewart", exist_ok=True)
json.dump(credits, open("out/stewart/sfx.json", "w"), indent=1)
print("missing:", [n for n, _, _ in WANT if n not in credits])
