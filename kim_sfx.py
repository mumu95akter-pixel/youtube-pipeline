"""Freesound (CC0 / CC-BY only) SFX for the Kim video.
Saves to public/assets/kim/sfx/*.mp3 and out/kim/sfx.json.
Requires FREESOUND_API_KEY env var.
"""
import json, os
import sfx

sfx.SFX_DIR = "assets/kim/sfx"
os.makedirs(f"public/{sfx.SFX_DIR}", exist_ok=True)
os.makedirs("out/kim", exist_ok=True)

# (name, freesound_query, duration_filter)
WANT = [
    ("ink_scratch",  "pen scratch ink paper writing soft",      "[0.3 TO 3]"),
    ("whoosh_soft",  "soft whoosh transition gentle air",        "[0.3 TO 2.5]"),
    ("page_rustle",  "paper rustle page turn book",              "[0.5 TO 4]"),
    ("paper_thud",   "paper slam soft thud document",            "[0.1 TO 1.5]"),
    ("whoosh_low",   "low whoosh swoosh transition",             "[0.2 TO 1.5]"),
    ("whoosh_deep",  "deep whoosh soft slow zoom out",           "[0.5 TO 3]"),
    ("shutter",      "camera shutter click photo single",        "[0.1 TO 0.8]"),
    ("tick",         "tick clock soft quiet single",             "[0.05 TO 0.4]"),
    ("bass_hit",     "bass hit soft low thud punch",             "[0.3 TO 2]"),
    ("sting_subtle", "subtle sting chime soft bright",           "[0.5 TO 3]"),
    ("particle_shimmer", "shimmer sparkle particle glass tinkle","[0.5 TO 4]"),
    ("crowd_murmur", "crowd murmur audience low background",     "[10 TO 60]"),
    ("f1_pass",      "formula one car engine pass race track",   "[3 TO 20]"),
    ("city_hum",     "city ambience hum street outdoor",         "[10 TO 60]"),
    ("fabric_rustle","clothes fabric rustle hangers wardrobe",   "[0.5 TO 5]"),
]

key = os.environ.get("FREESOUND_API_KEY", "")
if not key:
    print("No FREESOUND_API_KEY set – skipping SFX download")
    json.dump({}, open("out/kim/sfx.json", "w"))
else:
    used, credits = set(), {}
    for name, q, dur in WANT:
        got = sfx.fetch(q, dur, key, 1, name, used)
        if got:
            credits[name] = got[0]
    json.dump(credits, open("out/kim/sfx.json", "w"), indent=1)
    missing = [n for n, _, _ in WANT if n not in credits]
    print(f"Got {len(credits)}/{len(WANT)} SFX. Missing: {missing}")
