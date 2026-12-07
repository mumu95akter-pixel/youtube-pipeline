"""Freesound (CC0 / CC-BY only) SFX for Allison Mack -> public/assets/allison-mack/sfx/*.mp3 + public/data/sfx.json.
Brief: soft paper/document sounds on text reveals, a low sub hit on "120 years" and "thirty-six months",
camera shutter on photo reveals in scene_09. No whooshes, no stings. One query at a time (foreground)."""
import json, os, sys
sys.path.insert(0, "pipeline")
import sfx
sfx.SFX_DIR = "assets/allison-mack/sfx"
WANT = [
    ("paper1", "page turn", "[0.3 TO 2]"),
    ("paper2", "paper slide", "[0.3 TO 2.5]"),
    ("sub", "sub bass hit low boom cinematic", "[1.5 TO 6]"),
    ("shutter", "camera shutter click", "[0.15 TO 1.5]"),
]
key = os.environ["FREESOUND_API_KEY"]; used, got = set(), {}
P = "public/data/sfx.json"; prev = json.load(open(P, encoding="utf-8")) if os.path.exists(P) else {}
for name, q, dur in WANT:
    if os.path.exists(f"public/{sfx.SFX_DIR}/{name}.mp3") and name in prev:
        got[name] = prev[name]; used.add(prev[name].get("id")); continue
    print("query:", name, q, flush=True)
    r = sfx.fetch(q, dur, key, 1, name, used)
    if r: got[name] = r[0]
    json.dump(got, open(P, "w", encoding="utf-8"), indent=1)
json.dump(got, open(P, "w", encoding="utf-8"), indent=1)
print("missing:", [n for n, _, _ in WANT if n not in got])
for n, v in got.items(): print(n, "|", v.get("title"), "|", v.get("license"), "|", v.get("author") or v.get("username"), "|", v.get("url"))
