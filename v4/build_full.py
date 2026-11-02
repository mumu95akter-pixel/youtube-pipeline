"""Build renders/kim4.json (full video) from slot_map.json + vo_words.json + transcode_log.json.
Timeline is in FRAMES derived from VO word times (frame = round(seconds*30)); the VO is the master clock.
Chapter-title padding is added to the TIMELINE (scene offsets), never by stretching the VO."""
import json, math, glob, os, shutil, sys
from PIL import Image
FPS = 30
slots = json.load(open("v4/slot_map.json")); log = json.load(open("v4/transcode_log.json")); vo = json.load(open("public/data/vo_words.json"))
scenes = vo["scenes"]; ID = {s["slot"]: s for s in slots}
CHAPTER = {2: "Not My Book", 3: "Uganda, 2018", 4: "In Her Own Words", 5: "What's Left Out", 6: "The Word"}
EXTRA = {2: 1.2, 3: 2.2, 4: 1.2, 5: 1.2, 6: 1.2}   # seconds added before each scene (on top of the 0.6s gap); scene_03 = 1.0s black + title
shift, cum = {}, 0.0
for sc in scenes:
    cum += EXTRA.get(sc["scene"], 0); shift[sc["scene"]] = cum
def scene_of(t):
    s = 1
    for sc in scenes:
        if t >= sc["offset"] - 0.001: s = sc["scene"]
    return s
def T(t, scene=None): return t + shift[scene or scene_of(t)]
def st(i): return ID[i]["start"]
def en(i): return ID[i]["end"]
def F(sec): return int(round(sec * FPS))
os.makedirs("public/stills4", exist_ok=True)
for n in ("vogue2019_0", "nymag_0", "lewismx_3"): shutil.copy(f"v4/assets/{n}.jpg", f"public/stills4/{n}.jpg")
for f in glob.glob("v4/assets/*.jpg"): shutil.copy(f, "public/stills4/" + os.path.basename(f))
def still(asset):
    tag = asset.split()
    if tag[0] == "IMG": rel = f"stills4/{tag[1]}.jpg"
    else:
        sc, n = tag[0][1:3], tag[0][4:6]; rel = glob.glob(f"public/assets/kim/scene-{sc}/img-{n}.*")[0].replace("public/", "").replace("\\", "/")
    w, h = Image.open("public/" + rel).size
    return rel, w, h
CARDS = {"3": ("The local police believe him.", [3], 104), "4": ("They show up with guns out.", [4], 104),
         "5": ("“Ends up holding a gun to Kim Kardashian’s head.”", [4], 84), "14": ("I’m Amuse.", [], 130), "15": ("This is Senpai.", [2], 130),
         "16": ("Three people told Kim’s story this week.", [0], 88), "17": ("Lewis Hamilton Called Kim His Girlfriend. Then Her Book Dropped", [], 76),
         "36": ("It’s not the gun.", [3], 120), "37a": ("It’s who’s talking.", [2], 110),
         "41+42": ("“One of the policemen had a gun to Kim’s head.”", [6], 84), "45": ("2018 → 2022", [2], 150),
         "48": ("Kim hasn’t confirmed it.", [], 96), "49": ("Kanye hasn’t either.", [], 96), "56": ("Two.", [0], 300),
         "63b": ("“I really just want him to win.”", [], 86), "91": ("Fast recap.", [], 120), "113": ("Her reply was the dog.", [4], 110),
         "127": ("One word.", [], 110), "128": ("GIRLFRIEND.", [0], 230), "130": ("Tell me in the comments.", [], 96), "131+132": ("SENPAI", [0], 220)}
GR = {3: "cool", 6: "bright"}
seq = []
for s in slots:
    k, t = s["slot"], s["type"]; n = scene_of(s["start"])
    d = {"id": k, "scene": n, "startS": T(s["start"]), "text": s["text"], "grade": GR.get(n, "warm")}
    if t in ("PX", "ABS"): d.update(type="video", file=f"stock/v4_{k.replace('+', '_')}.mp4")
    elif t == "CLIP": d.update(type="video", file=f"clips/v4_{k.replace('+', '_')}.mp4")
    elif t == "PHOTO":
        rel, w, h = still(s["asset"]); d.update(type="photo", file=rel, w=w, h=h, move=["in", "panL", "panR"][len(seq) % 3])
    else:
        c = CARDS.get(k); d["type"] = "card"
        d["card"] = {"text": c[0], "accent": c[1], "size": c[2]} if c else {"text": s["text"], "accent": [], "size": 90}
        if k == "127": d["card"]["black"] = True
    seq.append(d)
# order + durations; insert chapter / black slots in scene gaps
out = []
for i, d in enumerate(seq):
    nxt = seq[i + 1] if i + 1 < len(seq) else None
    out.append(d)
    if nxt and nxt["scene"] != d["scene"] and nxt["scene"] in CHAPTER:
        n = nxt["scene"]; gs = T(scenes[d["scene"] - 1]["offset"] + scenes[d["scene"] - 1]["duration"] + 0.25, d["scene"])   # previous visual lingers 0.25s past its last word
        d["endS"] = gs; t0 = gs
        if n == 3:
            out.append({"id": "black3", "scene": n, "startS": t0, "type": "card", "text": "", "card": {"text": "", "black": True}, "endS": t0 + 1.0, "grade": "warm"}); t0 += 1.0
        out.append({"id": f"chapter{n}", "scene": n, "startS": t0, "type": "card", "text": CHAPTER[n], "card": {"text": CHAPTER[n], "accent": [], "size": 120, "enter": 0.25}, "endS": nxt["startS"], "grade": "warm"})
for i, d in enumerate(out):
    d["startF"] = F(d["startS"])
for i, d in enumerate(out):
    endS = d.get("endS")
    nxtF = out[i + 1]["startF"] if i + 1 < len(out) else None
    end = F(endS) if endS is not None else nxtF
    if end is None: end = F(ID["131+132"]["end"] + shift[7] + 0.4)
    d["durF"] = end - d["startF"]
# the very last card (end card) holds 8s so the music can fade out
out[-1]["durF"] += 8 * FPS
problems = []
for i, d in enumerate(out):
    if d["type"] == "video":
        l = log.get(d["id"])
        if not l: problems.append((d["id"], "no file")); continue
        clipF = int(math.floor(l["dur"] * FPS + 1e-6))
        if d["durF"] > clipF:
            gap = d["durF"] - clipF
            if gap <= 4 and i + 1 < len(out): d["durF"] = clipF; out[i + 1]["startF"] -= gap; out[i + 1]["durF"] += gap
            else: problems.append((d["id"], f"clip {clipF}f < slot {d['durF']}f"))
    d["push"] = d["type"] == "video" and ID.get(d["id"], {}).get("type") == "ABS"
total = max(d["startF"] + d["durF"] for d in out)
SL = {d["id"]: d for d in out}
ov = []
def O(kind, sid, dt, dur, **kw):
    d = SL[sid]; ov.append(dict(kind=kind, scene=d["scene"], startF=d["startF"] + F(dt), durF=F(dur), **kw))
def tagdur(sid): return max(1.4, min(2.8, SL[sid]["durF"] / FPS))
O("location", "1", 0.4, 2.6, text="Uganda · October 2018"); O("location", "38b", 0.0, 2.0, text="Uganda · October 2018")
O("source", "5", 0.8, 3.0, text="Citizen Kim (Viking, 2026)"); O("source", "41+42", 0.6, 3.6, text="Account: Farnaz Farjam, per the book")
O("source", "20", 0.4, 3.4, text="Citizen Kim (Viking, 2026)")
for sid in ("11", "28", "29"): O("source", sid, 0.2, tagdur(sid), text="Jimmy Kimmel Live")
O("source", "72a", 0.3, 3.4, text="LA Review of Books"); O("source", "101", 0.1, 2.8, text="Sky Sports F1"); O("source", "110", 0.2, 3.0, text="Kim Kardashian / Instagram"); O("source", "116a", 0.1, 2.6, text="TMZ")
O("source", "46", 0.1, (SL["50"]["startF"] + SL["50"]["durF"] - SL["46"]["startF"]) / FPS - 0.2, text="Unconfirmed · one producer’s memory, retold in a biography")
O("location", "109", 0.3, 2.8, text="Halo — the golden retriever")
for sid, name in (("92a", "Aspen"), ("92b", "Super Bowl"), ("93", "Tokyo"), ("94a", "Monaco"), ("95a", "Idaho"), ("95b", "Singapore"), ("96", "Instagram"), ("106", "Austin"), ("114", "Mexico City")):
    O("location", sid, 0.1, tagdur(sid), text=name)
for sid, nm, role in (("19", "Jonathan Van Meter", "Journalist, author"), ("37b", "Farnaz Farjam", "Executive Producer, Keeping Up With the Kardashians"), ("61", "Bianca Censori", "Kanye West’s wife"),
                      ("78", "MJ Corey", "Critic, wrote a competing Kardashian book"), ("99", "Martin Brundle", "Sky Sports F1")):
    O("name", sid, 0.0, max(2.6, SL[sid]["durF"] / FPS), text=nm, role=role)
O("stat", "20", 0.2, 3.5, value=352, suffix="", label="Pages · Viking · Tuesday"); O("stat", "103", 0.2, 3.4, value=44, suffix="%", label="British")
Q = [("11", "“Not my book.”", [2], 110, 1.2), ("28", "“It’s a little scary, because it’s not my book.”", [3], 72, 0.2), ("29", "“I know, probably a bad decision.”", [4], 78, 0.2),
     ("34a", "Her show. Her posts. Her timing.", [], 96, 0.1), ("54", "“I almost started to cry. But I spent years collecting them!”", [], 72, 0.2),
     ("58+59", "“She was so nice. She was everything to him.”", [], 78, 0.2), ("66+67", "“Sweeping it away, under the carpet.”", [5], 84, 0.4),
     ("75", "“Kardashian’s audacity is kept, but its costs are carefully snipped out.”", [9], 72, 0.2), ("82+83b", "“Perfected it by the time she got to Kylie.”", [1], 74, 0.1),
     ("85", "“Frozen in fight-or-flight.”", [2], 92, 0.3), ("101", "“OK, so we’re not talking today.”", [], 76, 0.2), ("105", "Hints. Photos. Never the word.", [4], 96, 0.1),
     ("108", "“My girlfriend’s kids, I love spending time with them.”", [1], 70, 0.2), ("121", "“A little scary.”", [], 100, 0.3)]
for sid, text, acc, size, dt in Q: O("quote", sid, dt, max(1.0, SL[sid]["durF"] / FPS - dt - 0.1), text=text, accent=acc, size=size)
d22 = SL["22"]["durF"] / FPS
O("inset", "22", 0.1, d22 / 2 - 0.1, file="stills4/vogue2019_0.jpg"); O("inset", "22", d22 / 2, d22 / 2 - 0.1, file="stills4/nymag_0.jpg")
O("inset", "79", 0.2, SL["79"]["durF"] / FPS - 0.3, file="assets/kim/scene-05/img-02.jpg"); O("inset", "122+123", 0.2, SL["122+123"]["durF"] / FPS - 0.3, file="stills4/lewismx_3.jpg")
for text, orig in (("but here’s what nobody talks about", 29.15), ("this is where it gets interesting", 61.9), ("the biggest reveal isn’t in the book", 135.25), ("wait for the ending", 215.3)):
    ov.append(dict(kind="hook", scene=scene_of(orig), startF=F(T(orig)), durF=F(1.5), text=text))
# voice: one normalised file per scene at its shifted offset
voice = [{"file": f"audio/v4_scene_0{sc['scene']}.wav", "startF": F(sc["offset"] + shift[sc["scene"]]), "durF": math.ceil(sc["duration"] * FPS), "gain": 1} for sc in scenes]
# ---- music cue sheet (levels are fractions of a -16 LUFS bed, i.e. relative to the VO) ----
music = []
def M(file, a, b, keys, fin=1.0, fout=1.0):
    music.append({"file": file, "startF": F(a), "durF": F(b) - F(a), "trimF": 0, "keys": [[round(t, 3), v] for t, v in keys], "fadeInF": max(1, F(fin)), "fadeOutF": max(1, F(fout))})
G, SLY, CALM = "audio/v4_music_groove.mp3", "audio/v4_music_sly.mp3", "audio/v4_music_calm.mp3"
a = T(st("6")); b = T(st("12a")); M(CALM, a, b, [(a, .08), (b, .08)], 1.0, 0.3)
a = T(st("12a")); b = T(st("32")) + 0.1
M(G, a, b, [(a, .12), (T(en("15")), .12), (T(en("15")) + 0.1, .35), (T(st("16")) - 0.1, .35), (T(st("16")), .12), (T(st("28")) - 0.3, .12), (T(st("28")), 0), (T(en("29")), 0), (T(en("29")) + 0.3, .12), (b, .12)], 0.05, 0.8)
a = T(st("32")) - 0.7; b = T(st("52")) + 0.2
M(CALM, a, b, [(a, .08), (T(st("41+42")) - 0.3, .08), (T(st("41+42")), 0), (T(en("41+42")) + 0.2, 0), (T(en("41+42")) + 0.7, .08), (b, .08)], 0.8, 0.8)
a = T(st("52")) - 0.6; b = T(st("56")) - 0.25; M(SLY, a, b, [(a, .10), (b, .10)], 0.9, 0.25)
a = T(st("57")) - 0.8; b = T(st("71")) - 0.2; M(CALM, a, b, [(a, .08), (T(en("69+70")), .08), (T(en("69+70")) + 0.15, .18), (b, .18)], 0.8, 1.0)
a = T(st("71")) - 0.6; b = T(st("84")) - 0.2
M(SLY, a, b, [(a, .11), (T(st("82+83a")) - 0.3, .11), (T(st("82+83a")), .05), (T(en("82+83b")), .05), (T(en("82+83b")) + 0.3, .11), (b, .11)], 0.9, 0.3)
a = T(st("84")) - 0.3; b = T(st("86+87")); M(CALM, a, b, [(a, .08), (b, .08)], 0.4, 0.4)
a = T(st("88")); b = T(st("117")) + 0.6
M(G, a, b, [(a, .15), (T(st("99")) - 0.3, .15), (T(st("99")), 0), (T(st("102")), 0), (T(st("102")) + 0.3, .15), (T(st("107")), .15), (T(st("107")) + 0.05, 0), (T(en("108")) + 0.2, 0), (T(en("108")) + 0.6, .15),
                  (T(en("113")), .15), (T(en("113")) + 0.2, .40), (T(st("114")) - 0.15, .40), (T(st("114")), .12), (T(st("117")) - 0.5, .12), (b, .12)], 0.05, 1.0)
a = T(st("117")) - 0.7; b = T(st("129")) + 0.4
M(CALM, a, b, [(a, .08), (T(st("127")) - 0.15, .08), (T(st("127")), 0), (T(en("128")), 0), (T(en("128")) + 0.15, .35), (T(st("129")) - 0.1, .35), (T(st("129")) + 0.1, .15), (b, .15)], 0.8, 0.4)
a = T(st("129")) - 0.3; b = total / FPS
M(G, a, b, [(a, .15), (T(en("131+132")), .15), (T(en("131+132")) + 0.3, .40), (b, .40)], 0.5, 8.0)
sfx = [{"file": "audio/v4_sting.mp3", "startF": F(T(en("101")) + 0.1), "durF": F(2.5), "vol": 0.12}]
props = {"totalFrames": total, "slots": out, "overlays": ov, "voice": voice, "music": music, "sfx": sfx}
json.dump(props, open("renders/kim4.json", "w"), indent=1)
print("frames", total, f"({total/FPS:.1f}s)", "slots", len(out), "overlays", len(ov), "problems", problems)
long_stills = [(d["id"], round(d["durF"] / FPS, 1)) for d in out if d["type"] == "photo" and d["durF"] > 3 * FPS]
print("stills over 3s:", long_stills)
print("shift per scene", {k: round(v, 1) for k, v in shift.items()})
