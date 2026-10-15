"""Second pass for the sounds roundup_sfx.py could not find (broader queries)."""
import json
import os

import sfx

sfx.SFX_DIR = "assets/roundup/sfx"
RETRY = [
    ("chirp", ["bird chirp", "bird tweet", "canary singing"], "[0.3 TO 6]"),
    ("paper", ["paper rustle", "paper shuffling", "page turn paper"], "[0.3 TO 6]"),
    ("timessquare", ["city street crowd traffic", "new york city street ambience", "busy city ambience"], "[8 TO 90]"),
    ("piano", ["piano note", "piano single note", "soft piano"], "[1 TO 10]"),
]
key = os.environ["FREESOUND_API_KEY"]
credits = json.load(open("out/roundup-sfx.json"))
used = set()
for name, queries, dur in RETRY:
    if name in credits:
        continue
    for q in queries:
        got = sfx.fetch(q, dur, key, 1, name, used)
        if got:
            credits[name] = got[0]
            break
json.dump(credits, open("out/roundup-sfx.json", "w"), indent=1)
print("missing:", [n for n, _, _ in RETRY if n not in credits])
