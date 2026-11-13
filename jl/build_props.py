"""slot_map + media + vo_words + music + sfx -> renders/jennifer-lawrence.json (Remotion props). All cuts in frames (round(sec*30))."""
import json, re, unicodedata, math, sys, os
sys.path.insert(0, "jl"); from picks import GFX_PHOTO, FEATURES
FPS = 30; O = "out/jennifer-lawrence"
d = json.load(open(f"{O}/slot_map.json")); slots = d["slots"]
media = json.load(open(f"{O}/media.json")); vo = json.load(open("public/data/vo_words.json"))
MUS = json.load(open(f"{O}/music.json")); SFX = json.load(open(f"{O}/sfx.json")); BL = json.load(open(f"{O}/bite_levels.json"))
def F(t): return int(round(t * FPS))
def norm(w): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())
words = [w | {"scene": sc["n"]} for sc in vo["scenes"] for w in sc["words"]]
IMG = lambda k: f"assets/jennifer-lawrence/img/{k}.jpg"
TV = ("kXa_udMniS8", "-atKHcWumA4")           # 2000s-era TV: scanlines + slight noise
GRADE = {1: "cold", 2: "minimal", 10: "dark", 11: "cold", 12: "cold", 15: "golden", 18: "minimal"}
# transitions INTO a scene (first slot of the scene)
TRANS = {2: "folder", 3: "cut", 4: "pageturn", 5: "dissolve", 6: "whip", 7: "slideup", 8: "cut", 9: "dissolve", 10: "cut", 11: "cut", 12: "pageturn",
         13: "cut", 14: "whip", 15: "leak", 16: "depth", 17: "depth", 18: "slowdissolve", 19: "fadeblack"}
POSTERS = ["ryan_wh_0", "ryan_sis_1", "ryan_ygm_1"]
def gfx_photos(kind):
    k = kind.split("=")[0]; arg = kind.split("=", 1)[1] if "=" in kind else ""; star = arg.split("+")[0]
    if k in ("filepage", "claimpage") and star in GFX_PHOTO: return [IMG(GFX_PHOTO[star])]
    if k == "statphoto": return [IMG(arg.split("|")[0])]
    if k == "logocard": return [IMG(arg)]
    if k == "features": return [IMG(x) for x in FEATURES[:5]]
    if k == "viralpost": return [IMG(GFX_PHOTO["viral"])]
    if k in ("trap", "verdict", "close") or (k == "folders" and arg == "which"): return [IMG(GFX_PHOTO["jl"])]
    if k == "compare": return [IMG(GFX_PHOTO["zell"]), IMG(GFX_PHOTO["jl"])]
    if k == "three": return [IMG(GFX_PHOTO[x]) for x in ("cox", "griffith", "davis")]
    if k == "stampgrid": return [IMG(GFX_PHOTO[x]) for x in ("grey", "montag", "hadid", "khloe", "fox", "teigen", "cox", "griffith", "davis", "ariana", "cowell", "kylie", "linda", "zell", "moriarty", "efron", "madonna", "kidman", "ryan")]
    if k == "posters": return [IMG(x) for x in POSTERS]
    if k == "split": return [IMG("jl_2023_7")] if False else [IMG(GFX_PHOTO["jl"])]
    if k == "mirror": return []
    return []
out, ovs, sfx, bites = [], [], [], []
def ov(kind, t0, dur, **kw): ovs.append(dict(kind=kind, startF=F(t0), durF=max(1, F(t0 + dur) - F(t0)), **kw))
def fx(name, t0, vol, dur=None, **kw): sfx.append(dict(file=SFX[name]["file"], startF=F(t0), durF=F(dur or 3.0), vol=vol, name=name, **kw))
seen_names = set(); shutters = 0; moves = ["in", "panR", "in", "panL", "out"]; mi = 0; prev_scene = None
for s in slots:
    t = s["asset"].split(":")[0]; o = dict(id=s["id"], scene=s["scene"], startF=F(s["start"]), durF=F(s["end"]) - F(s["start"]), text=s["text"], grade=GRADE.get(s["scene"], "warm"))
    if s["scene"] != prev_scene and s["type"] not in ("CARD", "BLACK"): o["trans"] = TRANS.get(s["scene"], "cut"); prev_scene = s["scene"]
    if t == "img":
        k = s["asset"][4:]; o.update(type="photo", file=IMG(k), move=("out" if s["id"].startswith("19") else moves[mi % 5]), reframe=bool(s.get("reframe")), flare=(k == "zell_2020_1"), hero=(k == "cut_cover_2")); mi += 1
    elif t in ("yt", "px") and s["id"] not in media:
        o.update(type="gfx", kind="missing_media", states=[], photos=[])
    elif t in ("yt", "px"):
        m = media[s["id"]]; vid = s["asset"][3:].split("@")[0]
        o.update(type="video", file=m["file"], handleF=F(m.get("handle", 0)), scan=t == "yt" and vid in TV)
        if s.get("bite"):
            g = BL[f"bite:{vid}@{s['bite']['i']}:{s['bite']['dur']:.1f}"] if f"bite:{vid}@{s['bite']['i']}:{s['bite']['dur']:.1f}" in BL else next(v for k, v in BL.items() if k.startswith(f"bite:{vid}@{s['bite']['i']}"))
            o.update(bite=True, biteVol=round(min(4.0, 10 ** (g["gain_db"] / 20)), 3))
    elif t == "gfx":
        kind = s["asset"][4:]
        if kind.startswith("mirror="):
            o.update(type="gfx", kind="mirror", file=media[s["id"]]["file"]) if s["id"] in media else o.update(type="gfx", kind="missing_media")
        else: o.update(type="gfx", kind=kind)
        o["states"] = [[F(a) - F(s["start"]), k] for a, k in s.get("states", [])]
        o["photos"] = gfx_photos(kind)
    elif t == "quote": o.update(type="quote", quote=s["asset"][6:], hold=("Which file" in s["asset"]) or ("As an old person" in s["asset"]) or ("blames the woman" in s["asset"] and "doesn't" in s["asset"]))
    elif t == "black": o.update(type="black")
    elif t == "card":
        o.update(type="card", kind=s["asset"][5:], title=s["see"])
        if s["asset"] == "card:file": o["title"] = next(c["text"] for c in vo["cards"] if c["kind"] == "file" and c.get("scene") == s["scene"])
    o["words"] = [dict(w=w["w"], f=F(w["s"]) - F(s["start"])) for w in words if s["start"] - 0.01 <= w["s"] < s["end"] - 0.01 and w["scene"] == s["scene"]]
    out.append(o)
    for spec in s["ov"]:
        m = re.match(r"^(\w+):(.*?)(?:@([\d.]+))?$", spec); k, val, a = m.group(1), m.group(2), m.group(3)
        t0 = float(a) if a else s["start"]; end = s["end"]
        if k == "name":
            nm, role = (val.split("|") + [""])[:2]
            if nm in seen_names: continue
            seen_names.add(nm); ov("name", t0 + 0.35, min(3.2, end - t0 - 0.4), text=nm, role=role, scene=s["scene"])
        elif k == "src": ov("src", t0 + 0.4, min(2.0, max(1.0, end - t0 - 0.5)), text=val, scene=s["scene"])
        elif k == "tag": ov("tag", t0 + 0.2, max(1.0, end - t0 - 0.3), text=val, scene=s["scene"])
        elif k == "hook": ov("hook", end - 1.6, 1.5, text=val, scene=s["scene"])
        elif k == "stat" and not s["asset"].startswith("gfx:social"): ov("stat", t0 + 0.15, max(1.2, end - t0 - 0.25), text=val, scene=s["scene"])
        elif k == "sub": ov("sub", t0 + 0.1, end - t0 - 0.2, text=val.strip('"'), scene=s["scene"])
        elif k == "stamp":
            st = t0 + (0.6 if not a else 0.25); o.setdefault("stamps", []).append([F(st) - F(s["start"]), val]); fx("stamp", st + 0.18, 0.22, 1.2)
        elif k == "sfx":
            if val == "paper": fx("paper", t0 + 0.1, 0.18, 1.5)
            elif val == "shutter" and shutters < 3: fx("shutter", t0 + 0.2, 0.2, 1.0); shutters += 1
            elif val == "press": fx("press", t0, 0.08, min(4, end - t0), fadeF=10)
            elif val == "bass_hit": fx("bass_hit", t0, 0.30, 2.5)
    if s.get("bite"): bites.append(o["id"])
# count-up ticks (one soft tick per digit)
for o in ovs:
    if o["kind"] == "stat":
        dg = min(8, len(re.sub(r"\D", "", o["text"])))
        for i in range(dg): fx("tick", o["startF"] / FPS + 0.15 + i * (1.2 / max(1, dg)), 0.10, 0.3)
for o in out:
    if o["type"] == "gfx" and o["kind"].split("=")[0] in ("asps", "statphoto", "rarestat", "social"):
        for i in range(6): fx("tick", o["startF"] / FPS + 0.3 + i * 0.2, 0.08, 0.3)
    if o["type"] == "card" and o["kind"] == "file": fx("paper", o["startF"] / FPS + 0.05, 0.2, 1.5)
# beds: room tone under 01, 11-12, 16 and all of 10; vinyl under the Dirty Dancing archive; typewriter under HuffPost + New Yorker
def bed(name, a, b, vol): sfx.append(dict(file=SFX[name]["file"], startF=F(a), durF=F(b) - F(a), vol=vol, name=name, loop=True, fadeF=20))
for sc, vol in ((1, 0.05), (10, 0.05), (11, 0.05), (12, 0.04), (16, 0.04)):
    ss = [s for s in slots if s["scene"] == sc and s["type"] not in ("CARD",)]
    bed("room_tone", ss[0]["start"], ss[-1]["end"], vol)
dd = [s for s in slots if s["scene"] == 3 and ("dd_" in s["asset"] or "DtwioaILJSU@0.5" in s["asset"] or "DtwioaILJSU@76" in s["asset"] or "statphoto" in s["asset"])]
for s in dd: bed("vinyl", s["start"], s["end"], 0.06)
for s in slots:
    if "anyone's business" in s["asset"] or s["asset"] == "img:newyorker_jl_8": bed("typewriter", s["start"], s["start"] + min(3.0, s["end"] - s["start"]), 0.06)
    if s["asset"] in ("img:zell_2020_1", "img:jl_oscars2013_2") or s["asset"].startswith("yt:WDU7zLAd2-U@86") or s["asset"].startswith("yt:RdFaNEmjqKE"): bed("press", s["start"], s["end"], 0.05)
# ---------------- audio: VO segments, music ----------------
voice = []
for sc in vo["scenes"]:
    for g in sc["segments"]: voice.append(dict(file=f"audio/n/scene_{sc['n']:02d}.wav", startF=F(g["at"]), fromF=F(g["from"]), durF=F(g["len"]) + 1))
music = [dict(file=t["file"], startF=F(t["start"]), durF=F(t["end"]) - F(t["start"]), keys=[[round(a, 3), round(p / 100 * 2.0, 4)] for a, p in t["keys"]], fadeInF=F(t["fadeIn"]), fadeOutF=F(t["fadeOut"]), name=t["name"]) for t in MUS["tracks"]]
T = vo["total"]
props = dict(fps=FPS, totalF=F(T), slots=out, overlays=sorted(ovs, key=lambda x: x["startF"]), voice=voice, music=music, sfx=sorted(sfx, key=lambda x: x["startF"]))
os.makedirs("renders", exist_ok=True); json.dump(props, open("renders/jennifer-lawrence.json", "w"), indent=0)
missing = [o["id"] for o in out if o["type"] == "video" and not os.path.exists("public/" + o["file"])]
print("slots", len(out), "overlays", len(ovs), "sfx", len(sfx), "music", len(music), "voice segs", len(voice), "bites", len(bites), "frames", F(T), "missing video", missing)
