"""Freesound (CC0 / CC-BY only) SFX for the Jaden Smith video -> public/assets/jaden-smith/sfx/*.mp3 + out/jaden-smith/sfx.json.
No cartoon sounds, horror stings, record scratch, laugh track, wedding bells or kiss sounds. Bleep = generated 1 kHz tone."""
import json, os, sys, subprocess
sys.path.insert(0, ".")
import sfx
sfx.SFX_DIR = "assets/jaden-smith/sfx"
WANT = [
    ("pop", "notification pop soft", "[0.1 TO 1]"),
    ("keys", "keyboard typing", "[1 TO 10]"),
    ("shutter", "camera shutter click", "[0.2 TO 2]"),
    ("murmur", "crowd murmur indoor", "[10 TO 180]"),
    ("whoosh", "soft whoosh transition", "[0.4 TO 2]"),
    ("slam", "book drop on table", "[0.2 TO 2]"),
    ("bass_hit", "sub bass drop low boom", "[1 TO 6]"),
    ("crowd", "concert crowd cheering ambience", "[10 TO 120]"),
    ("paris", "city street ambience pedestrians traffic", "[20 TO 300]"),
    ("tick", "soft click tick", "[0.03 TO 0.4]"),
    ("pin", "pop click short", "[0.05 TO 0.6]"),
    ("tumble", "wooden blocks falling", "[0.5 TO 4]"),
]
key = os.environ["FREESOUND_API_KEY"]; used, got = set(), {}
P = "out/jaden-smith/sfx.json"; prev = json.load(open(P)) if os.path.exists(P) else {}
for name, q, dur in WANT:
    if os.path.exists(f"public/assets/jaden-smith/sfx/{name}.mp3") and name in prev: got[name] = prev[name]; continue
    r = sfx.fetch(q, dur, key, 1, name, used)
    if r: got[name] = r[0]
os.makedirs("public/assets/jaden-smith/sfx", exist_ok=True)
b = "public/assets/jaden-smith/sfx/bleep.mp3"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=1000:duration=1.0:sample_rate=48000", "-af", "volume=0.35,afade=t=in:d=0.005,afade=t=out:st=0.995:d=0.005", "-ac", "2", "-b:a", "192k", b], check=True)
got["bleep"] = {"file": "assets/jaden-smith/sfx/bleep.mp3", "title": "1 kHz bleep (generated)", "author": "-", "license": "generated (no licence needed)"}
json.dump(got, open(P, "w"), indent=1)
print("missing:", [n for n, _, _ in WANT if n not in got])
for n, v in got.items(): print(n, "|", v.get("title"), "|", v.get("license"), "|", v.get("author") or v.get("username"))
