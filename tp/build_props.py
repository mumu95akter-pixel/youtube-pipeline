"""slot_map.json + media.json + vo_words.json -> renders/trump-plaza.json (Remotion props). All cuts in frames (round(sec*30))."""
import json, re, unicodedata
FPS = 30; O = "out/trump-plaza"
d = json.load(open(f"{O}/slot_map.json")); slots = d["slots"]
media = json.load(open(f"{O}/media.json")); vo = json.load(open("public/data/vo_words.json"))
SFX = json.load(open(f"{O}/sfx.json"))
def F(t): return int(round(t * FPS))
def norm(w): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())
words = [w | {"scene": sc["n"]} for sc in vo["scenes"] for w in sc["words"]]
def at(scene, phrase, nth=0):
    """time (s) of the first word of `phrase` in `scene` (nth occurrence)"""
    W = [w for w in words if w["scene"] == scene]; t = [norm(w["w"]) for w in W]; p = [norm(x) for x in phrase.split()]; hits = [i for i in range(len(t)) if t[i:i+len(p)] == p]
    return W[hits[nth]]["s"], W[hits[nth] + len(p) - 1]["e"]
ARCH_TV = ("xgQH7uLuLjY", "0Ft73A7TrQk", "3oT1fi4TCaw", "GGWjUYWatTo", "MQ-bBhHEs5E", "UwnTHH8Sdbs", "BrF8Uy2Y39c")
ARCH_BW = ("hG6kUnVsA8U", "Qssptk1sUyw", "RQDHUfnNXaY")
BW_IMG = ("nhl_plaque_2", "plaza1907_1", "plaza1907_0")
MOVES = ["in", "panR", "in", "panL"]
out_slots, ovs, sfx = [], [], []
def ov(kind, t0, dur, **kw): ovs.append(dict(kind=kind, startF=F(t0), durF=max(1, F(t0 + dur) - F(t0)), **kw))
def fx(name, t0, vol, dur=None):
    f = SFX[name]["file"]; ln = dur or 4.0; sfx.append(dict(file=f, startF=F(t0), durF=F(ln), vol=vol, name=name))
mi = 0; seen_names = set()
for s in slots:
    t = s["asset"].split(":")[0]; o = dict(id=s["id"], scene=s["scene"], startF=s["startF"], durF=s["durF"], text=s["text"], see=s["see"], grade=s["grade"])
    if t in ("img", "yt", "px") and s["id"] not in media:
        t = "gfx"; s = dict(s, asset="gfx:missing_media")
    if t == "img":
        m = media[s["id"]]; key = s["asset"][4:]
        o.update(type="photo", file=m["file"], move=("out" if s["id"].startswith("12") and key == "plaza_dusk_3" else MOVES[mi % 4]), bw=key in BW_IMG); mi += 1
        if key == "plaza_dusk_3" and s["id"] == "01-01": o["flare"] = True
    elif t in ("yt", "px"):
        m = media[s["id"]]; src = s["asset"][3:]
        pil = False
        if t == "yt":
            import subprocess
            S_ = open("tp/.scratch").read().strip(); f_ = src.split("@")[0]
            wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f"{S_}/yt/{f_}.mp4"], capture_output=True, text=True).stdout.strip().split(",")
            pil = int(wh[0]) / int(wh[1]) < 1.6
        pw = round(1080 * int(wh[0]) / int(wh[1])) if t == "yt" and pil else 1920
        o.update(type="video", pillar=False, pillarW=pw,  # fill is baked into the clip file (tp/media.py)
                  file=m["file"], handleF=F(m.get("handle", 0)), scan=t == "yt" and src[:11] in ARCH_TV, bw=t == "yt" and src[:11] in ARCH_BW)
    elif t == "gfx": o.update(type="gfx", kind=s["asset"][4:], states=[[F(a) - s["startF"], k] for a, k in s.get("states", [])])
    elif t == "quote": o.update(type="quote", quote=s["asset"][6:])
    elif t == "black": o.update(type="black")
    elif t == "card": o.update(type="card", kind=s["asset"][5:], title=s["see"])
    # words inside the slot (relative frames) for word-timed type
    o["words"] = [dict(w=w["w"], f=F(w["s"]) - s["startF"]) for w in words if s["start"] - 0.01 <= w["s"] < s["end"] - 0.01 and (s["scene"] == w["scene"])]
    out_slots.append(o)
    # overlays
    for spec in s["ov"]:
        m = re.match(r"^(\w+):(.*?)(?:@([\d.]+)(?:-([\d.]+))?)?$", spec); k, val, a, b = m.group(1), m.group(2), m.group(3), m.group(4)
        t0 = float(a) if a else s["start"]; end = float(b) if b else s["end"]
        if k == "name":
            nm, role = (val.split("|") + [""])[:2]
            if nm in seen_names: continue
            seen_names.add(nm); ov("name", t0 + (1.4 if s["asset"] == "gfx:wall_reveal" else 0.3), min(3.2, end - t0 - 0.35), text=nm, role=role, scene=s["scene"])
        elif k == "src": ov("src", t0 + 0.4, min(2.2, end - t0 - 0.5), text=val, scene=s["scene"])
        elif k == "loc": ov("loc", t0 + 0.3, min(2.6, end - t0 - 0.4), text=val, scene=s["scene"])
        elif k == "tag": ov("tag", t0 + 0.2, end - t0 - 0.3, text=val, scene=s["scene"])
        elif k == "hook": ov("hook", end - 1.6, 1.5, text=val, scene=s["scene"])
        elif k == "inset": ov("inset", t0, end - t0, file=f"assets/trump-plaza/img/{val}.jpg", scene=s["scene"])
        elif k == "stat": ov("stat", t0 + 0.15, end - t0 - 0.2, text=val, scene=s["scene"])
        elif k == "sil": ov("sil", t0 + 0.2, end - t0 - 0.3, text=val, scene=s["scene"])
        elif k == "gfx": ov("tlmark", t0 + 0.3, min(2.5, end - t0 - 0.4), text=val, scene=s["scene"])
        elif k == "sfx":
            if val == "register_ding": fx("register_ding", t0 + 1.6, 0.30, 3.0)
            elif val == "paper_slam":
                ts = at(3, "no contingencies")[0] + 0.24 if s["asset"] == "gfx:stamp_nocont" else t0 + 0.26
                fx("paper_slam", ts, 0.28, 1.5)
            elif val == "bass_hit": fx("bass_hit", t0, 0.30, 2.5)
            elif val == "creak": fx("creak", t0 + 0.8, 0.26, 1.0)
# count-up ticks for $ stats (one soft tick per digit)
for o in ovs:
    if o["kind"] == "stat":
        digits = len(re.sub(r"\D", "", o["text"]))
        for i in range(digits): fx("tick", o["startF"] / FPS + 0.15 + i * (1.3 / max(1, digits)), 0.12, 0.3)
# lens flare whoosh on the hero
fx("flare_whoosh", 0.6, 0.10, 1.3)
# ambience beds
def bed(name, a, b, vol):
    sfx.append(dict(file=SFX[name]["file"], startF=F(a), durF=F(b) - F(a), vol=vol, name=name, loop=True, fadeF=15))
for s in slots:
    if s["scene"] == 1 and s["asset"] in ("img:plaza_dusk_3", "px:plaza_px#0", "px:fifth#0") : bed("traffic", s["start"], s["end"], 0.07)
    if s["scene"] == 7 and s["asset"].startswith("px:fifth"): bed("traffic", s["start"], s["end"], 0.06)
    if s["scene"] == 2 and (s["asset"].startswith("yt:hG6k") or s["asset"].startswith("yt:Qssp") or s["asset"].split(":")[1] in BW_IMG):
        bed("vinyl", s["start"], s["end"], 0.10); bed("projector", s["start"], s["end"], 0.05)
    if s["scene"] in (2, 6) and any(x in s["asset"] for x in ("nrhZ", "palm_court", "plaza_lobby", "UwnTHH8Sdbs", "MDknZ28xVCA")):
        bed("lobby", s["start"], s["end"], 0.06); bed("strings", s["start"], s["end"], 0.03)
    if s["scene"] == 10 and s["type"] == "QUOTE": bed("typewriter", s["start"], s["start"] + min(3.0, s["end"] - s["start"]), 0.07)
# ---------------- music ----------------
def card(kind, scene=None):
    return next(c for c in vo["cards"] if c["kind"] == kind and (scene is None or c.get("scene") == scene))
scn = {s["n"]: s for s in vo["scenes"]}
def send(n): return scn[n]["offset"] + scn[n]["dur"]
T = vo["total"]; music = []
def track(file, a, b, keys, fin=1.0, fout=1.0):
    music.append(dict(file=f"audio/{file}", startF=F(a), durF=F(b) - F(a), keys=[[round(x, 3), v] for x, v in keys], fadeInF=F(fin), fadeOutF=F(fout)))
# 01 Investigations
hr0, hr1 = at(1, "He was right."); lp0, lp1 = at(1, "This is how Donald Trump lost the Plaza.")
x01 = card("chapter", 2)["start"] - 0.2
track("01_opening_Investigations.mp3", 0, x01 + 2.0, [[0, .14], [hr0 - .15, .14], [hr0, 0], [hr1 + .1, 0], [hr1 + .5, .14], [lp1 + .1, .14], [lp1 + .6, .35], [x01, .35], [x01 + 2.0, 0]], fin=0.8, fout=0.3)
# 02 Gymnopedie, swell on "The Plaza Accord."
pa0, pa1 = at(2, "The Plaza Accord."); bea = next(s for s in slots if s["asset"].startswith("yt:hG6k"))
track("02_history_Gymnopedie-No-1.mp3", x01, card("chapter", 3)["start"] + 1.8, [[x01, 0], [x01 + 2, .12], [bea["start"] - .3, .12], [bea["start"], 0], [bea["end"], 0], [bea["end"] + .4, .12], [pa0 - .3, .12], [pa0, .25], [pa1 + .4, .25], [pa1 + 1.0, .12]], fin=2.0, fout=1.8)
# 03 Sneaky Snitch, cut half a beat before "But it isn't the number that sank him."
bi0, _ = at(3, "But it isn't the number"); c3 = card("chapter", 3)["start"]
track("03_deal_Sneaky-Snitch.mp3", c3, bi0 - 0.25, [[c3, .12]], fin=1.0, fout=0.05)
# 04 Deliberate Thought: 10% rising to 20% over the occupancy math, hard cut on "No hotel on Earth", back in on "So why buy it"
c4 = card("chapter", 4)["start"]; om0, _ = at(4, "the Plaza needed to fill"); nh0, _ = at(4, "No hotel on Earth"); sw0, _ = at(4, "So why buy it"); c5 = card("chapter", 5)["start"]
track("04_debt-math_Deliberate-Thought.mp3", c4, c5 + 1.0, [[c4, .10], [om0, .10], [nh0 - .05, .20], [nh0, 0], [sw0 - .05, 0], [sw0, .14]], fin=1.0, fout=1.5)
# 05+06 Funkorama: 16% (25% in speech gaps), duck to 0 under Home Alone 2, 1.5s fade on "the money was running out."
ha = next(s for s in slots if s["asset"].startswith("yt:LDsV")); mo0, mo1 = at(6, "the money was running out.")
keys = [[c5, .16]]
gw = [w for w in words if w["scene"] in (5, 6)]
for a, b in zip(gw, gw[1:]):
    if b["s"] - a["e"] > 0.7 and not (ha["start"] - 1 < a["e"] < ha["end"] + 1) and a["e"] < mo0: keys += [[a["e"] + .05, .16], [a["e"] + .3, .25], [b["s"] - .25, .25], [b["s"] - .05, .16]]
keys += [[ha["start"] - .25, .16], [ha["start"], 0], [ha["end"], 0], [ha["end"] + .3, .16], [mo0, .16], [mo0 + 1.5, 0]]
track("05_80s_Funkorama.mp3", c5, mo0 + 1.6, sorted(keys), fin=1.0, fout=0.1)
# 07+08 Darkest Child: hard switch on "At the end of the eighties", 12%, swell to 40% on the last "Almost nobody." then out
ae0, _ = at(7, "At the end of the"); an0, an1 = at(8, "Almost nobody.", 1); c9 = card("chapter", 9)["start"]
track("06_crash_Darkest-Child.mp3", ae0 - 0.05, c9 - 0.4, [[ae0, .12], [an0 - .1, .12], [an0 + .2, .40], [an1 + .6, .40], [c9 - 1.2, .10]], fin=0.05, fout=0.8)
# 09+10 Wistful Harp 12%, 6% under the fake-wall reveal
wr = next(s for s in slots if s["asset"] == "gfx:wall_reveal"); c11 = card("chapter", 11)["start"]
track("07_singapore_Wistful-Harp.mp3", c9, c11 + 2.0, [[c9, .12], [wr["start"] - .3, .12], [wr["start"], .06], [wr["end"], .06], [wr["end"] + .4, .12]], fin=1.0, fout=2.0)
# 11+12 Clean Soul 10%, swell to 40% in the pause after "Just for other people."
_, jo1 = at(11, "Just for other people."); s12 = scn[12]["offset"]; _, sy1 = at(12, "See you next time.")
track("08_ending_Clean-Soul.mp3", c11, sy1 + 2.5, [[c11, .10], [jo1 + .05, .10], [jo1 + .35, .40], [s12 - .1, .40], [s12 + .4, .10]], fin=2.0, fout=2.5)
# end screen Blue Skies
track("09_endscreen_Blue-Skies.mp3", sy1 + 0.3, T, [[sy1 + .3, 0], [sy1 + 2.3, .35], [T - 8, .35], [T, 0]], fin=0.5, fout=0.2)
voice = [dict(file=s["file"], startF=s["offsetF"], durF=s["durF"] + 2) for s in vo["scenes"]]
# ad words (the 'Mona Lisa' full-page ad, revealed word by word as spoken)
def span(scene, a, b):
    s0, _ = at(scene, a); _, e1 = at(scene, b); return [dict(w=w["w"].strip('"“”'), f=F(w["s"])) for w in words if w["scene"] == scene and s0 - .01 <= w["s"] <= e1]
ad = [span(1, "I haven't purchased", "a building,"), span(1, "I have purchased", "a masterpiece."), span(1, "The Mona", "Lisa."), span(1, "I can never justify", "price I paid,"), span(1, "no matter how successful", "Plaza becomes.")]
props = dict(fps=FPS, total_ms=int(round(T * 1000)), totalF=F(T), slots=out_slots, overlays=sorted(ovs, key=lambda x: x["startF"]), voice=voice, music=music, sfx=sorted(sfx, key=lambda x: x["startF"]), ad=ad)
json.dump(props, open("renders/trump-plaza.json", "w"), indent=0)
print("slots", len(out_slots), "overlays", len(ovs), "sfx", len(sfx), "music", len(music), "frames", F(T))
