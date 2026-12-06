"""Freesound (CC0 / CC-BY only) SFX for the Buffett video -> public/assets/warren-buffett/sfx/*.mp3 + out/warren-buffett/sfx.json.
NEVER: cash register, cartoon, record scratch, laugh track, horror stings, explosions."""
import json, os, sys
sys.path.insert(0, "pipeline")
import sfx
sfx.SFX_DIR = "assets/warren-buffett/sfx"
WANT = [
    ("whoosh", "soft whoosh swish", "[0.3 TO 1.5]"),
    ("tick", "soft click tick", "[0.03 TO 0.4]"),
    ("coin", "single coin drop table", "[0.2 TO 2]"),
    ("paper", "paper rustle", "[0.3 TO 3]"),
    ("pen", "pencil writing", "[1 TO 10]"),
    ("clock", "clock ticking", "[3 TO 30]"),
    ("thud", "soft low impact thud", "[0.3 TO 3]"),
    ("riser", "riser swell", "[1 TO 10]"),
    ("crowd", "crowd murmur indoor", "[5 TO 180]"),
    ("cards", "playing cards shuffle", "[1 TO 6]"),
    ("car", "car interior idle", "[5 TO 60]"),
    ("can", "soda can open", "[0.3 TO 3]"),
    ("room_tone", "quiet room tone", "[20 TO 240]"),
    ("flash", "camera flash", "[0.1 TO 3]"),
    ("piano_note", "piano single note", "[2 TO 15]"),
]
key = os.environ["FREESOUND_API_KEY"]; used, got = set(), {}
P = "out/warren-buffett/sfx.json"; prev = json.load(open(P)) if os.path.exists(P) else {}
for name, q, dur in WANT:
    if os.path.exists(f"public/assets/warren-buffett/sfx/{name}.mp3") and name in prev: got[name] = prev[name]; continue
    r = sfx.fetch(q, dur, key, 1, name, used)
    if r: got[name] = r[0]
json.dump(got, open(P, "w"), indent=1)
print("missing:", [n for n, _, _ in WANT if n not in got])
for n, v in got.items(): print(n, "|", v.get("title"), "|", v.get("license"), "|", v.get("author") or v.get("username"))
