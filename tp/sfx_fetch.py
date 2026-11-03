"""Freesound (CC0 / CC-BY only) SFX for Trump Plaza -> public/assets/trump-plaza/sfx/*.mp3 + out/trump-plaza/sfx.json"""
import json, os, sys
sys.path.insert(0, ".")
import sfx
sfx.SFX_DIR = "assets/trump-plaza/sfx"
WANT = [
    ("traffic", "new york city street traffic ambience", "[20 TO 120]"),
    ("lobby", "lobby crowd murmur indoor", "[20 TO 180]"),
    ("strings", "string quartet", "[15 TO 180]"),
    ("vinyl", "vinyl crackle loop", "[10 TO 90]"),
    ("projector", "film projector running", "[10 TO 90]"),
    ("paper_slam", "paper slam", "[0.2 TO 4]"),
    ("register_ding", "cash register", "[0.3 TO 5]"),
    ("tick", "soft click tick", "[0.03 TO 0.4]"),
    ("bass_hit", "deep bass hit impact boom", "[1 TO 6]"),
    ("typewriter", "typewriter typing", "[3 TO 30]"),
    ("creak", "wooden door creak slide", "[0.8 TO 6]"),
    ("flare_whoosh", "soft airy whoosh", "[0.4 TO 2.5]"),
]
key = os.environ["FREESOUND_API_KEY"]; used, got = set(), {}
prev = json.load(open("out/trump-plaza/sfx.json")) if os.path.exists("out/trump-plaza/sfx.json") else {}
for name, q, dur in WANT:
    if os.path.exists(f"public/assets/trump-plaza/sfx/{name}.mp3") and name in prev: got[name] = prev[name]; continue
    r = sfx.fetch(q, dur, key, 1, name, used)
    if r: got[name] = r[0]
os.makedirs("out/trump-plaza", exist_ok=True); json.dump(got, open("out/trump-plaza/sfx.json", "w"), indent=1)
print("missing:", [n for n, _, _ in WANT if n not in got])
for n, v in got.items(): print(n, "|", v.get("title"), "|", v.get("license"), "|", v.get("username"), "|", v.get("file"))
