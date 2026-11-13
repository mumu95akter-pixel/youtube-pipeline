"""Freesound (CC0 / CC-BY only) SFX for the Jennifer Lawrence video -> public/assets/jennifer-lawrence/sfx/*.mp3 + out/jennifer-lawrence/sfx.json"""
import json, os, sys
sys.path.insert(0, ".")
import sfx
sfx.SFX_DIR = "assets/jennifer-lawrence/sfx"
WANT = [
    ("paper", "paper folder slide", "[0.3 TO 3]"),
    ("stamp", "rubber stamp", "[0.2 TO 2]"),
    ("shutter", "camera shutter click", "[0.2 TO 2]"),
    ("room_tone", "office ambience room tone", "[20 TO 240]"),
    ("press", "paparazzi camera flash", "[3 TO 90]"),
    ("vinyl", "vinyl crackle loop", "[10 TO 90]"),
    ("typewriter", "typewriter typing", "[3 TO 30]"),
    ("tick", "soft click tick", "[0.03 TO 0.4]"),
    ("bass_hit", "sub bass drop low boom", "[1 TO 6]"),
]
key = os.environ["FREESOUND_API_KEY"]; used, got = set(), {}
P = "out/jennifer-lawrence/sfx.json"; prev = json.load(open(P)) if os.path.exists(P) else {}
for name, q, dur in WANT:
    if os.path.exists(f"public/assets/jennifer-lawrence/sfx/{name}.mp3") and name in prev: got[name] = prev[name]; continue
    r = sfx.fetch(q, dur, key, 1, name, used)
    if r: got[name] = r[0]
json.dump(got, open(P, "w"), indent=1)
print("missing:", [n for n, _, _ in WANT if n not in got])
for n, v in got.items(): print(n, "|", v.get("title"), "|", v.get("license"), "|", v.get("username"), "|", v.get("file"))
