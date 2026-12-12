"""plan + vo_words + media -> renders/supermodels-90s.json (Remotion props) + out/supermodels-90s/slot_map.json/.md.
All times in frames = round(sec*30). Narration-first (B1): a slot starts just before its anchor word, inside the pause (never mid-word).
Per entry: ERA card (02/14/26 on the spoken line; 41 = the 2.0 s pre-gap, no spoken line) -> NUMBER beat -> BIRTH CARD (name sentence, min 3 s, THEN|NOW or lock) -> plan slots; NOW badge overlay.
Audio = the single pre-mixed public/audio/sm90_mix.wav (VO + music), so no per-slot audio here."""
import json, math, os, re, sys
sys.path.insert(0, "tools"); sys.path.insert(0, "videos/supermodels-90s")
from vo_split import norm_words as NW
from sm_align import load
from plan import E, PX
from people import PEOPLE
FPS = 30; O = "out/supermodels-90s"
A = load(); vo = json.load(open("public/data/vo_words.json", encoding="utf-8"))
TOTALF = json.load(open("public/data/music_plan.json"))["frames"]
CL = json.load(open(f"{O}/clips_cut.json", encoding="utf-8")); PXU = json.load(open(f"{O}/px_used.json", encoding="utf-8"))
PP = {p["scene"]: p for p in PEOPLE}
F = lambda t: int(round(t * FPS))
img = lambda n: f"images/sm90/{n}.jpg"
has = lambda n: os.path.exists(f"public/images/sm90/{n}.jpg")
ERA = {1: ("ERA 1", "The glamazons"), 2: ("ERA 2", "The supermodel boom"), 3: ("ERA 3", "The new faces"), 4: ("ERA 4", "The late-90s breakouts")}
ERA_SC = {"02": 1, "14": 2, "26": 3, "41": 4}
TEASE = {"14": 16, "26": 34}           # era-line payoff tile (blurred silhouette, no name): First Lady -> scene 16, Marvel -> scene 34
NOWW = ("now", "today", "these days", "since then", "her second act")
MOOD_X = {"quiet_lake", "quiet_home_window", "sunrise_walk", "candle_light", "ocean_waves", "camera_flashes", "runway_lights", "empty_runway",
          "magazine_pages", "retro_tv", "open_book", "film_camera", "paris_street", "italian_lake", "london_market"}
BADGE_AT = {"02": "and in june twenty twenty-five", "03": "she and her husband sued", "06": "she never really stopped modeling",
            "15": "then she went into a business", "16": "then, in two thousand eight", "17": "she still models now and then",
            "18": "later, she became a tv judge", "21": "then, in september twenty twenty-six", "23": "she still acts",
            "25": "and in august twenty twenty-six", "28": "she just chose a quiet life",
            "30": "then she played erin reagan", "32": "in argentina, she's still a superstar", "33": "and today she's",
            "38": "then, in twenty eighteen, she came back", "41": "she earned a master's degree", "47": "in two thousand seven, she launched",
            "49": "she stepped back from modeling", "51": "and she became the first female owner"}   # the clear "present" line where no Today/These days/Now opener exists
FACES12 = [3, 16, 2, 34, 51, 5, 43, 48, 7, 8, 24, 50]   # cold-open faces (all clothed THEN/NOW thumbs)


def tokens(sid): return A.tokens[sid]


def find(sid, phrase, after=-1.0):
    q = NW(phrase); t = [x[0] for x in tokens(sid)]
    for i in range(len(t) - len(q) + 1):
        if t[i:i + len(q)] == q and tokens(sid)[i][1] >= after - 1e-6: return i
    raise SystemExit(f"anchor not found: {sid} '{phrase}' after {after:.2f}")


def bound(sid, i):
    T = tokens(sid); s = T[i][1]
    if i == 0: return max(0.0, s - 0.05)
    return s - min(0.12, max(0.0, (s - T[i - 1][2]) / 2))


def sent_start_idx(sid, s):
    return find(sid, " ".join(s["text"].split()[:3]), s["start"] - 0.05) if s["text"].split() else 0


def px_name(spec):
    k, _, n = spec.partition("#"); return f"sm90_{k}_{PX[k][int(n) if n else 0]}", k


def nowpic(sc):
    p = PP.get(sc)
    if p and has(f"p{sc:02d}_now"): return img(f"p{sc:02d}_now")
    if p and has(f"p{sc:02d}_then"): return img(f"p{sc:02d}_then")
    return None


def visual(sc, v):
    p = PP.get(sc)
    if v.startswith("P@"):
        s2, role = v[2:].split(":"); s2 = int(s2); n = f"p{s2:02d}_{role}"
        return dict(kind="photo", file=img(n), score=2, label=PP[s2]["name"])
    if v in ("P:then", "P:now"):
        role = v[2:]; n = f"p{sc:02d}_{role}"
        if not has(n): n = f"p{sc:02d}_{'then' if role == 'now' else 'now'}"
        if not has(n): return dict(kind="gfx", g="namecard", name=p["name"], era=p["era"], score=2)
        return dict(kind="photo", file=img(n), chip=role.upper() if n.endswith(role) else None, score=2)
    if v == "PRIV": return dict(kind="gfx", g="priv", name=p["name"], photo=img(f"p{sc:02d}_then") if has(f"p{sc:02d}_then") else None, score=2)
    if v.startswith("O:"):
        n = f"obj_{sc:02d}_{v[2:]}"
        if not has(n): raise SystemExit(f"missing object image {n}")
        return dict(kind="photo", file=img(n), obj=True, score=2)
    if v.startswith("X:"):
        n, k = px_name(v[2:]); m = PXU.get(n)
        if not m: raise SystemExit(f"missing pexels {n} (scene {sc})")
        return dict(kind="video", file=m["file"], handleF=0, maxdur=min(8.0, m["dur"] - 0.1), stock=n, score=1 if k in MOOD_X else 2)
    if v.startswith("W:"):
        m = CL[v[2:]]; return dict(kind="video", file=m["file"], handleF=F(m["handle"]), maxdur=m["dur"] - m["handle"] - 0.05, yt=v[2:], score=2)
    if v.startswith("T:"):
        parts = v[2:].split("|"); top, big, small = (parts + ["", ""])[:3] if len(parts) > 1 else ("", parts[0], "")
        return dict(kind="gfx", g="text", top=top, big=big, small=small, score=2)
    if v == "FACES": return dict(kind="gfx", g="faces", files=[f"images/sm90/grid/p{x:02d}.jpg" for x in FACES12], score=2)
    if v == "GRID50": return dict(kind="gfx", g="grid50", files=[f"images/sm90/grid/p{x:02d}.jpg" for x in range(2, 52)], score=2)
    return dict(kind="gfx", g=v.lower(), score=2)


slots, ovs, prog = [], [], []
SCN = sorted(A.sentences)
for idx, sid in enumerate(SCN):
    sc = int(sid); p = PP.get(sc); S = A.sentences[sid]; T = tokens(sid)
    s0 = A.offsets[sid]; end_all = A.offsets[SCN[idx + 1]] if idx + 1 < len(SCN) else TOTALF / FPS
    pieces = []   # (t0, dict, anchor)
    first_plan = None
    if idx + 1 < len(SCN) and SCN[idx + 1] == "41": end_all -= 2.0          # the era-4 card owns the 2.0 s pre-gap
    if p:
        if sid in ERA_SC:
            e = ERA_SC[sid]; t0 = s0 - 2.0 if sid == "41" else s0
            ts = next((s for s in S if s["text"].lower().startswith("and ")), None) if sid in TEASE else None
            tsc = TEASE.get(sid); tile = (img(f"p{tsc:02d}_then") if has(f"p{tsc:02d}_then") else img(f"p{tsc:02d}_now")) if tsc else None
            pieces.append((t0, dict(kind="gfx", g="era", era=e, title=ERA[e][0], sub=ERA[e][1], tile=tile,
                                    teaseF=F(ts["start"] - t0) if ts else None, score=2), "era card"))
        # number sentence: the sentence whose text starts with "Number" / "And number"
        ns = next(s for s in S if re.match(r"^(and )?number ", s["text"].lower()))
        ni = sent_start_idx(sid, ns)
        pieces.append((bound(sid, ni), dict(kind="gfx", g="number", n=p["n"], era=p["era"], score=2), ns["text"][:40]))
        prog.append(dict(n=p["n"], startF=F(bound(sid, ni))))
        # name sentence: first sentence after the number sentence that starts with the name (Cicciolina: "Ilona Staller ...")
        ii = find(sid, p["name"].split()[0], ns["start"] + 0.01); id0 = bound(sid, ii)     # the name itself (surprise-first: after the hook)
        nsent = [s for s in S if s["start"] <= T[ii][1] + 1e-6][-1]
        later = [s for s in S if s["start"] > nsent["start"]]
        id1 = bound(sid, sent_start_idx(sid, later[0])) if later else end_all
        id1 = max(id1, id0 + 3.0)
        then = img(f"p{sc:02d}_then") if has(f"p{sc:02d}_then") else None
        now = img(f"p{sc:02d}_now") if has(f"p{sc:02d}_now") and not p["priv"] else None
        pieces.append((id0, dict(kind="gfx", g="idcard", name=p["name"], born=p["born"], age=p["age"], age_n=p["age_n"], era=p["era"], then=then,
                                 now=now, priv=bool(p["priv"]), badge=p["badge"], score=2), "birth card"))
        first_plan = id1
        # NOW badge: first sentence after the birth card that starts with a now-word (or the plan's first now-anchor)
        bs = next((s for s in S if s["start"] >= nsent["end"] - 0.01 and any(s["text"].lower().startswith(w) for w in NOWW)), None)
        bt = bound(sid, find(sid, BADGE_AT[sid])) if sid in BADGE_AT else bs["start"] if bs else None
        if bt is not None: ovs.append(dict(kind="badge", startF=F(bt), durF=F(2.5), text=p["badge"], era=p["era"]))
        else: print("no now-line badge:", sid)
        ovs.append(dict(kind="label", scene=sc, startF=None, durF=F(2.0), text=p["name"], era=p["era"]))   # placed after the birth-card slot (below)
    for anc, v in E[sid]:
        i = find(sid, anc); t0 = bound(sid, i)
        if first_plan and t0 < first_plan:
            t0 = first_plan
        pieces.append((t0, visual(sc, v), anc))
    if sc == 1: pieces[0] = (0.0,) + pieces[0][1:]
    pieces.sort(key=lambda x: x[0])
    for k, (t0, vd, anc) in enumerate(pieces):
        t1 = pieces[k + 1][0] if k + 1 < len(pieces) else end_all
        if t1 - t0 < 0.05: continue
        slots.append(dict(scene=sc, a=t0, b=t1, anchor=anc, **vd))

# split over-long slots: clips stop at their length (the entry's other photo / next stock pick continues), photos hold for their whole anchor span (no then/now alternation)
out = []
for s in slots:
    L = s["b"] - s["a"]; sc = s["scene"]; p = PP.get(sc)
    if s["kind"] == "video" and L > s["maxdur"]:
        cut = s["a"] + s["maxdur"]; out.append(dict(s, b=cut)); rest = dict(scene=sc, a=cut, b=s["b"], anchor=s["anchor"] + " (cont.)", score=s["score"])
        alt = nowpic(sc) if p else None
        if alt: out.append(dict(rest, kind="photo", file=alt))
        else: out.append(dict(rest, kind="gfx", g="hold", era=p["era"] if p else 0))
        continue
    if s["kind"] == "gfx" and p and ((s["g"] == "number" and L > 3.2) or (s["g"] == "text" and L > 6.0)):
        cut = s["a"] + (2.5 if s["g"] == "number" else L / 2); out.append(dict(s, b=cut))
        pic = img(f"p{sc:02d}_then") if s["g"] == "number" and has(f"p{sc:02d}_then") else nowpic(sc)
        if pic: out.append(dict(scene=sc, a=cut, b=s["b"], kind="photo", file=pic, anchor=s["anchor"] + " (cont.)", score=2))
        else: out[-1]["b"] = s["b"]
        continue
    out.append(s)
slots = out
for k, s in enumerate(slots):
    s["startF"] = F(s["a"]); s["durF"] = max(1, F(s["b"]) - F(s["a"]))
slots.sort(key=lambda s: s["startF"])
for a, b in zip(slots, slots[1:]): a["durF"] = b["startF"] - a["startF"]
slots[-1]["durF"] = TOTALF - slots[-1]["startF"]
slots = [s for s in slots if s["durF"] > 0]
merged = []
for s in slots:   # no flash frames: under 0.5 s is absorbed by the previous slot
    if merged and s["durF"] < 15: merged[-1]["durF"] += s["durF"]
    else: merged.append(s)
slots = merged
MOVES = ["in", "panR", "out", "panL"]; TR = ["push", "wipe", "dissolve"]
for k, s in enumerate(slots):
    s["id"] = f"s{k:04d}"
    if s["kind"] == "photo": s["move"] = MOVES[k % 4]
    if s.get("g") == "number": s["trans"] = TR[(s["n"] - 1) % 3]
    if s.get("yt"):
        m = CL[s["yt"]]; ch = (m.get("channel") or "").strip()
        if ch: ovs.append(dict(kind="src", startF=s["startF"] + 6, durF=min(s["durF"] - 6, 75), text=ch))
    s.pop("a"); s.pop("b"); s.pop("maxdur", None)
for o in ovs:   # top-left name label: 2 s, starting 6 frames after the entry's birth card ends (so it never sits on the THEN|NOW card)
    if o["kind"] == "label":
        c = next(x for x in slots if x["scene"] == o["scene"] and x.get("g") == "idcard"); o["startF"] = c["startF"] + c["durF"] + 6; o.pop("scene")
prog.append(dict(n=0, startF=F(A.offsets["52"])))   # no "n / 50" on the close
assert slots[0]["startF"] == 0 and sum(s["durF"] for s in slots) == TOTALF
props = dict(totalF=TOTALF, slots=slots, overlays=sorted(ovs, key=lambda o: o["startF"]), progress=prog, audio="audio/sm90_mix.m4a")
json.dump(props, open("renders/supermodels-90s.json", "w", encoding="utf-8"), ensure_ascii=False)

# slot map + B1 score
W = vo["words"]; SM = []; good = 0
for s in slots:
    a, b = s["startF"], s["startF"] + s["durF"]
    words = " ".join(w["word"] for w in W if a <= w["frame"] < b)
    asset = s.get("file") or s.get("g")
    SM.append(dict(id=s["id"], scene=s["scene"], startF=a, endF=b, sec=round(s["durF"] / FPS, 2), kind=s["kind"], asset=asset, anchor=s.get("anchor", ""),
                   score=s.get("score", 2), words=words))
    if s.get("score", 2) == 2: good += s["durF"]
json.dump(SM, open(f"{O}/slot_map.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
with open(f"{O}/slot_map.md", "w", encoding="utf-8") as f:
    f.write(f"# Slot map — {len(SM)} slots, {TOTALF} frames; B1 score 2 = {100 * good / TOTALF:.1f}% of runtime\n\n| id | sc | start | sec | kind | asset | score | words |\n|---|---|---|---|---|---|---|---|\n")
    for r in SM: f.write(f"| {r['id']} | {r['scene']:02d} | {r['startF'] / FPS:.2f} | {r['sec']} | {r['kind']} | {r['asset']} | {r['score']} | {r['words'][:110]} |\n")
lens = sorted(s["durF"] for s in slots)
print("slots", len(slots), "overlays", len(ovs), "score2 %.1f%%" % (100 * good / TOTALF), "min/median/max s", lens[0] / 30, lens[len(lens) // 2] / 30, lens[-1] / 30)
