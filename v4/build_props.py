"""Build renders/kim4_test.json (or the full props) from slot_map.json + vo_words.json.
Timeline in FRAMES from the voiceover word times (frame = round(seconds*30)); VO is the master clock.
Usage: python v4/build_props.py test [seconds]   |   python v4/build_props.py full"""
import json, sys, math
FPS = 30
mode = sys.argv[1] if len(sys.argv) > 1 else "test"
LIMIT = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
slots = json.load(open("v4/slot_map.json")); log = json.load(open("v4/transcode_log.json")); vo = json.load(open("public/data/vo_words.json"))
scenes = vo["scenes"]
def scene_of(t):
    s = 1
    for sc in scenes:
        if t >= sc["offset"] - 0.001: s = sc["scene"]
    return s
GRADE = {3: "cool", 6: "bright"}
# card copy for slots whose text differs from the narration (accent = word indexes). Others fall back to the narration text.
CARDS = {"3": {"text": "The local police believe him.", "accent": [3], "size": 104},
         "4": {"text": "They show up with guns out.", "accent": [4], "size": 104},
         "5": {"text": "“Ends up holding a gun to Kim Kardashian’s head.”", "accent": [4], "size": 84}}
def sid(k): return k.replace("+", "_")
out = []
for s in slots:
    t = s["type"]; k = s["slot"]
    d = {"id": k, "scene": scene_of(s["start"]), "startF": round(s["start"] * FPS), "text": s["text"], "type": "card"}
    if t in ("PX", "ABS"): d.update(type="video", file=f"stock/v4_{sid(k)}.mp4")
    elif t == "CLIP": d.update(type="video", file=f"clips/v4_{sid(k)}.mp4")
    elif t == "PHOTO": d.update(type="photo", file=None, asset=s["asset"])
    elif t == "CARD" and k in CARDS: d["card"] = CARDS[k]
    d["grade"] = GRADE.get(d["scene"], "warm")
    out.append(d)
out[0]["startF"] = 0
for i, d in enumerate(out):
    end = out[i + 1]["startF"] if i + 1 < len(out) else round(slots[-1]["show_until"] * FPS)
    d["durF"] = end - d["startF"]
# a clip that is shorter than its slot by <=4 frames (0.13s, inside the +-0.15s cut tolerance): cut the next visual in early.
# anything longer is an error (B3: never freeze/loop to fill).
problems = []
for i, d in enumerate(out):
    if d["type"] == "video":
        l = log.get(d["id"])
        if not l: problems.append((d["id"], "no transcoded file")); continue
        clipF = int(math.floor(l["dur"] * FPS + 1e-6))
        if d["durF"] > clipF:
            gap = d["durF"] - clipF
            if gap <= 4 and i + 1 < len(out): d["durF"] = clipF; out[i + 1]["startF"] -= gap; out[i + 1]["durF"] += gap; d["note"] = f"next cut {gap}f early"
            else: problems.append((d["id"], f"clip {clipF}f < slot {d['durF']}f"))
total = max(d["startF"] + d["durF"] for d in out)
if mode == "test":
    total = int(LIMIT * FPS); out = [d for d in out if d["startF"] < total]
    for d in out: d["durF"] = min(d["durF"], total - d["startF"]) if d["startF"] + d["durF"] > total else d["durF"]
overlays = [{"kind": "location", "text": "Uganda · October 2018", "scene": 1, "startF": 12, "durF": 80},
            {"kind": "source", "text": "Citizen Kim (Viking, 2026)", "scene": 1, "startF": round(11.2 * FPS), "durF": 90}]
# scene_01 cue sheet: no music until "Kim didn't tell that story." (slot 6), then Clean Soul at 8% (relative to a -16 LUFS bed)
s6 = next(d for d in out if d["id"] == "6")["startF"]
voice = [{"file": "audio/v4_scene_01.wav", "startF": 0, "durF": math.ceil(scenes[0]["duration"] * FPS), "gain": 1}]
music = [{"file": "audio/v4_music_calm.mp3", "startF": s6, "durF": math.ceil(scenes[0]["duration"] * FPS) - s6, "trimF": 0, "vol": 0.08, "fadeInF": 30, "fadeOutF": 60}]
props = {"totalFrames": total, "slots": out, "overlays": overlays, "voice": voice, "music": music}
json.dump(props, open("renders/kim4_test.json" if mode == "test" else "renders/kim4.json", "w"), indent=1)
print(mode, "frames", total, "slots", len(out), "problems", problems)
for d in out[:12]: print(d["id"], d["type"], d["startF"], d["durF"], d.get("note", ""))
