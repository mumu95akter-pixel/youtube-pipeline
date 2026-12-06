"""slot_map + media + images + timeline + music + sfx -> renders/warren-buffett.json (Remotion props). All cuts in frames (round(sec*30)).
Pre-rendered pieces (R9: chapter cards, Hook counter + its freeze, Gates share table) -> renders/warren-buffett-pre.json -> public/clips/wb_pre_<name>.mp4."""
import json, os, re, sys
sys.path.insert(0, "videos/warren-buffett"); from picks import REVEAL, CHAPTER_BG, FINAL
FPS = 30; O = "out/warren-buffett"; IMG = "assets/warren-buffett/img"; BG = "assets/warren-buffett/bg"
d = json.load(open(f"{O}/slot_map.json", encoding="utf-8")); slots = d["slots"]
media = json.load(open(f"{O}/media.json")); imgs = json.load(open(f"{O}/images.json"))
TL = json.load(open("public/data/timeline.json", encoding="utf-8")); MUS = json.load(open(f"{O}/music.json")); SFX = json.load(open(f"{O}/sfx.json"))
def F(t): return int(round(t * FPS))
words = TL["words"]
LEDGER = {2: ("99%", 0.0, 0.25), 3: ("2034", 0.25, 0.5), 4: ("$63B", 0.5, 0.75), 5: ("$47B → 0", 0.75, 1.0)}
out, ovs, sfx, pre = [], [], [], []
def ov(kind, t0, dur, **kw): ovs.append(dict(kind=kind, startF=F(t0), durF=max(1, F(t0 + dur) - F(t0)), **kw))
def fx(name, t0, vol, dur=None): sfx.append(dict(file=SFX[name]["file"], startF=F(t0), durF=F(dur or min(6.0, SFX[name]["duration_ms"] / 1000)), vol=vol, name=name))
def wfirst(s, pat, after=0):
    for w in words:
        if s["start"] - 0.01 <= w["s"] < s["end"] and re.sub(r"[^0-9a-z$.%]", "", w["w"].lower()).startswith(pat) and w["s"] >= after: return w["s"]
    return None
MOVES = ["in", "panR", "out", "panL"]; mi = 0; seen_names = set()
for s in slots:
    t = s["asset"].split(":")[0]; sid = f"{s['anchor']}@{s['start']:.2f}"
    o = dict(id=s["anchor"], scene=s["scene"], startF=F(s["start"]), durF=F(s["end"]) - F(s["start"]), text=s.get("text", ""))
    o["words"] = [dict(w=w["w"], f=F(w["s"]) - F(s["start"])) for w in words if s["start"] - 0.01 <= w["s"] < s["end"] - 0.01]
    if t in ("yt", "px"):
        o.update(type="video", file=media.get(sid, {}).get("file", "clips/MISSING.mp4"))
    elif t == "img":
        k = s["asset"][4:]; m = imgs[k]
        o.update(type="photo", file=f"{IMG}/{k}.jpg", bg=f"{BG}/{k}.jpg", portrait=m["w"] / m["h"] < 1.5, move=MOVES[mi % 4]); mi += 1
    elif t == "black":
        o.update(type="black")
    elif t == "pre":
        name = s["asset"][4:]
        if name == "chapter":
            led, a, b = LEDGER[s["scene"]]; name = f"chapter_{s['scene']:02d}"
            pre.append(dict(name=name, piece="chapter", durF=o["durF"], title=s["see"].split(": ", 1)[1].split(" (")[0], ledger=led, tl0=a, tl1=b,
                            bg=f"{BG}/{CHAPTER_BG[s['scene']]}.jpg", leak=s["scene"] in (2, 5)))
            fx("whoosh", s["start"] + 0.95, 0.20); fx("piano_note", s["start"] + 1.0, 0.18, 2.5)
        elif name == "counter":
            land = F(wfirst(s, "billion") or s["start"] + 6) - o["startF"]
            pre.append(dict(name="counter", piece="counter", mode="count", durF=o["durF"], land=land)); fx("riser", s["start"], 0.12); fx("thud", s["start"] + land / FPS, 0.25)
        elif name == "counter_wait":
            pre.append(dict(name="counter_wait", piece="counter", mode="wait", durF=o["durF"], land=0)); fx("tick", s["start"] + 0.05, 0.12)
        elif name == "sharetable":
            pre.append(dict(name="sharetable", piece="sharetable", durF=o["durF"])); fx("paper", s["start"] + 0.1, 0.12)
            z = (14 + 4 * 3 + 2 * 18 + 22) / FPS; fx("thud", s["start"] + z, 0.18); fx("thud", s["start"] + z + 0.2, 0.18)
        o.update(type="pre", file=f"clips/wb_pre_{name}.mp4")
    elif t == "card":
        o.update(type="gfx", kind="final", photo=f"{IMG}/{FINAL}.jpg"); fx("piano_note", s["start"] + 0.1, 0.30, 6.0)
    elif t == "gfx":
        kind, _, arg = s["asset"][4:].partition("=")
        o.update(type="gfx", kind=kind, arg=arg)
        if kind == "silhouettes" and arg.startswith("reveal"): o["photos"] = [f"{IMG}/{k}.jpg" for k in REVEAL]
        if kind == "final": o["photo"] = f"{IMG}/{FINAL}.jpg"
        if kind == "doc": fx("paper", s["start"] + 0.05, 0.14)
        if kind == "countdown": fx("clock", s["start"] + 0.2, 0.08, min(4.0, s["end"] - s["start"] - 0.3))
        if kind in ("big157", "gates47"): fx("thud", s["start"] + 0.5, 0.18)
        if kind == "kinetic": fx("whoosh", s["start"], 0.07)
        if kind == "books": fx("paper", s["start"] + 0.2, 0.10)
    out.append(o)
    for spec in s["ov"]:
        k, _, val = spec.partition(":"); end = s["end"]; t0 = s["start"]
        if k == "name":
            nm, role = (val.split("|") + [""])[:2]
            if nm in seen_names: continue
            seen_names.add(nm); ov("name", t0 + 0.3, min(3.2, end - t0 - 0.35), text=nm, role=role)
        elif k == "src": ov("src", t0 + 0.3, max(1.0, min(2.4, end - t0 - 0.4)), text=val)
        elif k == "tag": ov("tag", t0 + 0.15, max(0.8, end - t0 - 0.25), text=val)
        elif k == "sub": ov("sub", t0 + 0.1, end - t0 - 0.2, text=val.strip('"'))
        elif k == "hook": ov("hook", max(t0 + 0.2, end - 1.7), 1.5, text=val)
        elif k == "stat":
            v0 = val.split("|")[0]; ws = wfirst(s, v0.lower().replace(",", "")[:4]) or (t0 + 0.6)
            ov("stat", t0 + 0.2, max(1.2, end - t0 - 0.3), text=val, landF=max(6, F(ws) - F(t0 + 0.2))); fx("tick", ws, 0.06)
        elif k == "prices":
            t1 = s["start"]; ps = []
            for p in ("$2.61", "$2.95", "$3.17"):
                w = next(x for x in words if x["s"] >= t1 - 0.01 and x["w"].startswith(p)); ps.append([p, F(w["s"]) - F(t0 + 0.1)]); t1 = w["s"]; fx("coin", w["s"], 0.22)
            ovs.append(dict(kind="prices", startF=F(t0 + 0.1), durF=F(end) - F(t0 + 0.1), prices=ps))
# the final line card (06-22) runs on through the final hold as one sequence (no restart)
m2 = []
for o in out:
    if m2 and o["type"] == "gfx" and o.get("kind") == "final" and m2[-1].get("kind") == "final": m2[-1]["durF"] += o["durF"]; continue
    m2.append(o)
out = m2
# ---------------- audio ----------------
voice = []
for sc in TL["scenes"]:
    for g in sc["segments"]:
        voice.append(dict(file=sc["file"], startF=F(g["at"]), fromF=F(g["frm"]), durF=F(g["len"]) + 1))
for b in TL["inserts"]:
    voice.append(dict(file=f"audio/wb_bites/{b['key']}.wav", startF=F(b["start"]), fromF=0, durF=F(b["dur"]) + 1, bite=b["key"]))
music = [dict(file=m["file"], startF=F(m["start"]), durF=F(m["end"]) - F(m["start"]), offF=F(m["offset"]), name=m["title"],
              keys=[[round(a, 3), round(p / 100 * 2.0, 4)] for a, p in m["keys"]], fadeInF=F(m["fadeIn"]), fadeOutF=F(m["fadeOut"])) for m in MUS["tracks"]]
totalF = F(TL["total"])
props = dict(fps=FPS, totalF=totalF, slots=out, overlays=sorted(ovs, key=lambda x: x["startF"]), voice=voice, music=music, sfx=sorted(sfx, key=lambda x: x["startF"]))
json.dump(props, open("renders/warren-buffett.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
json.dump(pre, open("renders/warren-buffett-pre.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
gaps = [(a["id"], b["id"]) for a, b in zip(out, out[1:]) if a["startF"] + a["durF"] != b["startF"]]
miss = sorted({o["file"] for o in out if o.get("file") and not o["type"] == "pre" and not os.path.exists("public/" + o["file"])} |
              {v["file"] for v in voice + music + sfx if not os.path.exists("public/" + v["file"])})
print("slots", len(out), "overlays", len(ovs), "sfx", len(sfx), "voice", len(voice), "music", len(music), "pre", len(pre), "frames", totalF,
      "end", out[-1]["startF"] + out[-1]["durF"], "gaps", gaps[:5], "missing", miss[:8], len(miss))
