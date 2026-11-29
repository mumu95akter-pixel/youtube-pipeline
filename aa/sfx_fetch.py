"""Freesound (CC0 / CC-BY only) SFX for the adult-actresses video -> public/assets/aa/sfx/*.mp3 + out/adult-actresses-then-vs-now/sfx.json.
Never: kiss, wolf whistle, boing, cartoon, record scratch, laugh track, horror sting, cash register, camera-shutter bursts."""
import json, os, sys
sys.path.insert(0, ".")
import sfx
sfx.SFX_DIR = "assets/aa/sfx"
WANT = [
    ("whoosh_soft", "soft whoosh transition", "[0.4 TO 2]"), ("whoosh_fast", "fast whoosh swish", "[0.3 TO 1.5]"),
    ("tick", "soft click tick", "[0.03 TO 0.4]"), ("chime", "soft bell chime notification", "[0.5 TO 3]"),
    ("stamp", "stamp", "[0.1 TO 2]"), ("applause", "audience applause", "[3 TO 15]"),
    ("ballot", "paper drop", "[0.2 TO 3]"), ("pin", "pop click short", "[0.05 TO 0.6]"),
    ("paper", "paper slap", "[0.1 TO 2]"), ("vinyl", "vinyl crackle loop", "[5 TO 60]"),
    ("murmur", "restaurant chatter walla", "[10 TO 180]"), ("room_radio", "radio studio room tone", "[5 TO 120]"),
    ("static", "radio static short", "[0.2 TO 1.5]"), ("keys", "typing", "[3 TO 60]"),
    ("room_court", "empty hall room tone", "[5 TO 120]"), ("clink", "wine glass clink", "[0.2 TO 2]"),
    ("arena", "arena crowd ambience", "[10 TO 120]"), ("projector", "film projector running", "[5 TO 60]"),
]
key = os.environ["FREESOUND_API_KEY"]; used, got = set(), {}
P = "out/adult-actresses-then-vs-now/sfx.json"; prev = json.load(open(P)) if os.path.exists(P) else {}
os.makedirs("public/assets/aa/sfx", exist_ok=True)
for name, q, dur in WANT:
    if os.path.exists(f"public/assets/aa/sfx/{name}.mp3") and name in prev: got[name] = prev[name]; continue
    r = sfx.fetch(q, dur, key, 1, name, used)
    if r: got[name] = r[0]
    print(name, "ok" if r else "MISSING", flush=True)
json.dump(got, open(P, "w"), indent=1)
