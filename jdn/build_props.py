"""slot_map + media + vo_words + music + sfx -> renders/jaden-smith.json (Remotion props). All cuts in frames (round(sec*30))."""
import json, re, unicodedata, os, sys
sys.path.insert(0, "jdn"); from picks import GFX_PHOTO
FPS = 30; O = "out/jaden-smith"
d = json.load(open(f"{O}/slot_map.json")); slots = d["slots"]
media = json.load(open(f"{O}/media.json")); vo = json.load(open("public/data/vo_words.json", encoding="utf-8"))
MUS = json.load(open(f"{O}/music.json")); SFX = json.load(open(f"{O}/sfx.json")); BL = json.load(open(f"{O}/bite_levels.json"))
def F(t): return int(round(t * FPS))
def norm(w): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())
words = [w | {"scene": sc["n"]} for sc in vo["scenes"] for w in sc["words"]]
SC = {s["n"]: s for s in vo["scenes"]}
def at(sc, phrase):
    W = SC[sc]["words"]; t = [norm(w["w"]) for w in W]; p = [norm(x) for x in phrase.split()]
    i = next(i for i in range(len(t)) if t[i:i+len(p)] == p); return W[i]["s"], W[i + len(p) - 1]["e"]
IMG = lambda k: f"assets/jaden-smith/img/{k}.jpg"
TV = ("L8SDaFtfP00", "Aq7wGdITcz0")                       # 2007-2014 TV archive: scanlines + slight noise
TRANS = {2: "cut", 3: "leak", 4: "cut", 5: "cut", 6: "cut", 7: "dissolve", 8: "cut", 9: "cut"}
s4 = [s for s in slots if s["scene"] == 4 and s["type"] not in ("CARD", "BLACK")]; a4, b4 = s4[0]["start"], s4[-1]["end"]
warm9, _ = at(9, "So, as far as anyone can prove,")
out, ovs, sfx = [], [], []
def ov(kind, t0, dur, **kw): ovs.append(dict(kind=kind, startF=F(t0), durF=max(1, F(t0 + dur) - F(t0)), **kw))
def fx(name, t0, vol, dur=None, **kw): sfx.append(dict(file=SFX[name]["file"], startF=F(t0), durF=F(dur or 3.0), vol=vol, name=name, **kw))
def bed(name, a, b, vol): sfx.append(dict(file=SFX[name]["file"], startF=F(a), durF=F(b) - F(a), vol=vol, name=name, loop=True, fadeF=20))
seen = set(); moves = ["in", "panR", "in", "panL", "out"]; mi = 0; prev = None; shutters = 0; slams = 0
for s in slots:
    t = s["asset"].split(":")[0]; sc = s["scene"]
    grade = s["grade"]
    if grade == "dark_to_warm": grade = "dark" if s["start"] < warm9 - 0.05 else "warmdoc"
    o = dict(id=s["id"], scene=sc, startF=F(s["start"]), durF=F(s["end"]) - F(s["start"]), text=s["text"], grade=grade)
    if grade == "coldblue": o["desat"] = round(min(1, max(0, (s["start"] - a4) / max(1, b4 - a4))), 3)
    if sc != prev and s["type"] not in ("CARD", "BLACK"): o["trans"] = TRANS.get(sc, "cut"); prev = sc
    if t == "img":
        k = s["asset"][4:]; o.update(type="photo", file=IMG(k), move=("out" if sc == 9 else moves[mi % 5]), reframe=False); mi += 1
        if k.startswith("lamy") or k.startswith("les_deux") or k.startswith("owens_lamy"): o["move"] = "panL" if mi % 2 else "panR"   # R3: no slow zooms into Lamy's face
    elif t in ("yt", "px"):
        if s["id"] not in media: o.update(type="gfx", kind="missing_media", states=[], photos=[])
        else:
            m = media[s["id"]]; vid = s["asset"][3:].split("@")[0]
            o.update(type="video", file=m["file"], handleF=F(m.get("handle", 0)), scan=t == "yt" and vid in TV, light=t == "yt")
            if "FAKE" in s["note"]: o["fake"] = True
            if s.get("bite"):
                g = next(v for k, v in BL.items() if k.startswith(f"bite:{vid}@"))
                o.update(bite=True, biteVol=round(min(4.0, 10 ** (g["gain_db"] / 20)), 3))
                pf = re.search(r"picfix:([\d.]+)-([\d.]+)", s["note"]); src_in = float(s["asset"].split("@")[1])
                if pf: o["picfix"] = [F(float(pf.group(1)) - src_in), F(float(pf.group(2)) - src_in)]
                bm = re.search(r"bleep:([\d.]+)-([\d.]+)", s["note"])
                if bm: fx("bleep", s["start"] + float(bm.group(1)) - src_in, 0.32, float(bm.group(2)) - float(bm.group(1)))
    elif t == "gfx":
        kind = s["asset"][4:]; fam = kind.split("=")[0]
        o.update(type="gfx", kind=kind, states=[[F(a) - F(s["start"]), k] for a, k in s.get("states", [])], photos=GFX_PHOTO.get(fam, []))
        if fam == "lamytl": o["panels"] = [media.get("panel-02-courthouse", {}).get("file", ""), media.get("panel-02-stage", {}).get("file", ""), IMG("hotel_chelsea_0")]
        if kind == "tweets=school": o["plate"] = media.get("panel-05-hallway", {}).get("file")
        if fam == "parissplit": o["panel"] = media.get("panel-08-lamy", {}).get("file", "")
    elif t == "quote": o.update(type="quote", quote=s["asset"][6:])
    elif t == "black": o.update(type="black")
    elif t == "card":
        o.update(type="card", kind=s["asset"][5:], title=s["see"])
        if s["asset"] == "card:chapter":
            fx("whoosh", s["start"] + 0.05, 0.16, 1.5)
            if s["see"].startswith("The Internet"): o["trans"] = "glitch"    # the ONE glitch: 04 -> 05
    o["words"] = [dict(w=w["w"], f=F(w["s"]) - F(s["start"])) for w in words if s["start"] - 0.01 <= w["s"] < s["end"] - 0.01 and w["scene"] == sc]
    if s["asset"].startswith("quote:The only true"): o["durF"] += 0; o["hold"] = True
    out.append(o)
    fam = s["asset"][4:].split("=")[0] if t == "gfx" else ""
    for spec in s["ov"]:
        m = re.match(r"^(\w+):?(.*?)(?:@([\d.]+))?$", spec); k, val, a = m.group(1), m.group(2), m.group(3)
        t0 = float(a) if a else s["start"]; end = s["end"]
        if k == "name":
            nm, role = (val.split("|") + [""])[:2]
            if nm in seen: continue
            seen.add(nm); ov("name", t0 + 0.35, min(3.2, end - t0 - 0.4), text=nm, role=role, scene=sc, side=("right" if fam == "split28" and nm.startswith("Mich") else "left"))
        elif k == "src": ov("src", t0 + 0.4, min(2.0, max(1.0, end - t0 - 0.5)), text=val, scene=sc)
        elif k == "tag": ov("tag", t0 + 0.2, max(1.0, end - t0 - 0.3), text=val, scene=sc)
        elif k == "chips": ov("chips", t0 + 0.2, max(1.0, end - t0 - 0.3), text=val, scene=sc)
        elif k == "hook": ov("hook", end - 1.6, 1.5, text=val, scene=sc)
        elif k == "stat" and fam not in ("split28", "xstack"):
            ov("stat", t0 + 0.15, max(1.2, end - t0 - 0.25), text=val, scene=sc)
            dg = min(8, len(re.sub(r"\D", "", val)))
            for i in range(dg): fx("tick", t0 + 0.3 + i * (1.2 / max(1, dg)), 0.08, 0.3)
        elif k == "sub": ov("sub", t0 + 0.1, end - t0 - 0.2, text=val.strip('"'), scene=sc)
        elif k == "callback" and val == "married":
            ms, _ = at(9, "married for twenty."); ov("married", ms - 0.1, 2.4, scene=sc)
        elif k == "sfx":
            if val == "pop": fx("pop", t0 + 0.35, 0.16, 1.0)
            elif val == "keys": fx("keys", t0 + 0.1, 0.07, min(2.5, end - t0))
            elif val == "slam" and slams < 3: fx("slam", t0 + 0.25, 0.22, 1.5); slams += 1
            elif val == "bass_hit": fx("bass_hit", t0 + 0.05, 0.30, 2.5)
            elif val == "pin": fx("pin", t0 + (0.7 if fam == "mappin" else 1.5), 0.2, 0.8)
            elif val == "tumble": fx("tumble", t0 + 0.4, 0.2, 3.0)
            elif val == "crowd": bed("crowd", t0, end, 0.06)
            elif val == "paris": bed("paris", t0, end + 6.0, 0.05)
# count-up ticks on the split-screen numbers and the 80% card
for o in out:
    k = (o.get("kind") or "").split("=")[0]
    if o["type"] == "gfx" and k == "split28":
        for st0, kk in (o["states"] or [[0, o["kind"]]]):
            for i in range(2): fx("tick", (o["startF"] + st0) / FPS + 0.3 + i * 0.4, 0.08, 0.3)
    if o["type"] == "gfx" and k == "xstack" and any("80" in kk for _, kk in o["states"]):
        st0 = next(a for a, kk in o["states"] if "80" in kk)
        for i in range(2): fx("tick", (o["startF"] + st0) / FPS + 0.3 + i * 0.4, 0.08, 0.3)
# camera shutters (02, max 3) + fashion-show murmur under the runway / show footage (02, 08)
for s in slots:
    if s["scene"] == 2 and s["type"] == "PHOTO" and shutters < 3: fx("shutter", s["start"] + 0.2, 0.16, 1.0); shutters += 1
    if s["asset"].startswith(("yt:s_Ym0g0Dgqc", "yt:F51dWvqxWxE", "gfx:parissplit")) and s["scene"] in (2, 8): bed("murmur", s["start"], s["end"], 0.05)
# ---------------- audio: VO segments, music ----------------
voice = []
for sc in vo["scenes"]:
    for g in sc["segments"]: voice.append(dict(file=f"audio/n/scene_{sc['n']:02d}.wav", startF=F(g["at"]), fromF=F(g["from"]), durF=F(g["len"]) + 1))
music = [dict(file=t["file"], startF=F(t["start"]), durF=F(t["end"]) - F(t["start"]), keys=[[round(a, 3), round(p / 100 * 2.0, 4)] for a, p in t["keys"]], fadeInF=F(t["fadeIn"]), fadeOutF=F(t["fadeOut"]), name=t["name"])
         for t in MUS["tracks"] if os.path.exists("public/" + t["file"])]
T = vo["total"]
props = dict(fps=FPS, totalF=F(T), slots=out, overlays=sorted(ovs, key=lambda x: x["startF"]), voice=voice, music=music, sfx=sorted(sfx, key=lambda x: x["startF"]))
os.makedirs("renders", exist_ok=True); json.dump(props, open("renders/jaden-smith.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
missing = [o["id"] for o in out if o["type"] == "video" and not os.path.exists("public/" + o["file"])] + [o["id"] for o in out if o.get("kind") == "missing_media"]
print("slots", len(out), "overlays", len(ovs), "sfx", len(sfx), "music", len(music), "voice segs", len(voice), "frames", F(T), "slams", slams, "missing", missing)
