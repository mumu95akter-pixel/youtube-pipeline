"""plan + vo_words + media -> renders/adult-stars-part2.json (Remotion props) + out/adult-stars-part2/slot_map.json/.md.
All times in frames = round(sec*30). Narration-first (B1): a slot starts just before its anchor word, inside the pause (never mid-word).
Per entry: ERA card (02/12/26/41) -> NUMBER beat -> BIRTH CARD (name sentence, min 3 s, THEN|NOW or lock) -> plan slots; NOW badge overlay.
Audio = the single pre-mixed public/audio/as2_mix.wav (VO + music + stings), so no per-slot audio here."""
import json, math, os, re, sys
sys.path.insert(0, "tools"); sys.path.insert(0, "videos/adult-stars-part2")
import gen_vo as G
from as2_align import load
from plan import E, PX
from people import PEOPLE, HIDENAME
FPS = 30; O = "out/adult-stars-part2"
A = load(); vo = json.load(open("public/data/vo_words.json", encoding="utf-8"))
TOTALF = json.load(open("public/data/music_plan.json"))["frames"]
CL = json.load(open(f"{O}/clips_cut.json", encoding="utf-8")); PXU = json.load(open(f"{O}/px_used.json", encoding="utf-8"))
PP = {p["scene"]: p for p in PEOPLE}
F = lambda t: int(round(t * FPS))
img = lambda n: f"images/as2/{n}.jpg"
has = lambda n: os.path.exists(f"public/images/as2/{n}.jpg")
ERA = {1: ("ERA ONE", "The pioneers"), 2: ("ERA TWO", "Going global"), 3: ("ERA THREE", "The reinventors"), 4: ("ERA FOUR", "The internet generation")}
ERA_SC = {"02": 1, "12": 2, "26": 3, "41": 4}
NOWW = ("now", "today", "these days", "her second act")
LITERAL_X = {"rome_campidoglio", "white_house", "taipei_mrt", "calligraphy_brush", "auction_gavel", "easycard_gate", "oboe", "swimming_pool", "wrestling_ring",
             "makeup_brushes", "makeup_chair", "spray_paint", "la_street_art", "la_murals", "prague_old_town", "hiroshima", "san_diego", "sao_paulo",
             "manila_skyline", "comic_con", "duke_chapel", "oregon_state", "european_parliament", "montecitorio", "rome_forum", "rome_street", "rome_vespa",
             "vintage_radio", "calculator_ledger", "house_framing", "laptop_business", "typewriter_crime", "ballot_box", "physical_therapy", "campaign_rally",
             "martial_arts", "graduation_caps", "painting_easel", "superhero_cape", "magazine_pages", "taipei_101", "shanghai_night", "calligraphy_paper",
             "newspaper_press", "newsroom", "church_interior", "courthouse", "tv_studio", "fashion_studio", "cinema_marquee", "gaming_setup", "protest_placards",
             "california_highway", "union_meeting", "idol_stage", "tokyo_street", "dreamcatcher", "film_camera_vintage", "concert_lights", "microphone_stage"}


def tokens(sid): return A.tokens[sid]


def find(sid, phrase, after=-1.0):
    q = G.norm_words(phrase); t = [x[0] for x in tokens(sid)]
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
    k, _, n = spec.partition("#"); return f"as2_{k}_{PX[k][int(n) if n else 0]}", k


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
        return dict(kind="video", file=m["file"], handleF=0, maxdur=min(8.0, m["dur"] - 0.1), stock=n, score=2 if k in LITERAL_X else 1)
    if v.startswith("W:"):
        m = CL[v[2:]]; return dict(kind="video", file=m["file"], handleF=F(m["handle"]), maxdur=m["dur"] - m["handle"] - 0.05, yt=v[2:], score=2)
    if v.startswith("T:"):
        a, _, b = v[2:].partition("|"); top, big = (a, b) if b else ("", a)
        return dict(kind="gfx", g="text", top=top, big=big, score=2)
    if v.startswith("HEAD:"): return dict(kind="gfx", g="head", key=v[5:], score=2)
    return dict(kind="gfx", g=v.lower(), score=2)


slots, ovs, prog = [], [], []
SCN = sorted(A.sentences)
for idx, sid in enumerate(SCN):
    sc = int(sid); p = PP.get(sc); S = A.sentences[sid]; T = tokens(sid)
    s0 = A.offsets[sid]; end_all = A.offsets[SCN[idx + 1]] if idx + 1 < len(SCN) else TOTALF / FPS
    pieces = []   # (t0, dict, anchor)
    first_plan = None
    if p:
        if sid in ERA_SC:
            e = ERA_SC[sid]; pieces.append((s0, dict(kind="gfx", g="era", era=e, title=ERA[e][0], sub=ERA[e][1], score=2), "era card"))
        # number sentence: the sentence whose text starts with "Number" / "And number"
        ns = next(s for s in S if re.match(r"^(and )?number ", s["text"].lower()))
        ni = sent_start_idx(sid, ns)
        pieces.append((bound(sid, ni), dict(kind="gfx", g="number", n=p["n"], era=p["era"], score=2), ns["text"][:40]))
        prog.append(dict(n=p["n"], startF=F(bound(sid, ni))))
        # name sentence: first sentence after the number sentence that starts with the name (Cicciolina: "Ilona Staller ...")
        key = G.norm_words({3: "Ilona", 28: "Katsuni"}.get(sc, p["name"].split()[0]))[0]
        nsent = next(s for s in S if s["start"] > ns["start"] and G.norm_words(s["text"])[:1] == [key])
        ii = sent_start_idx(sid, nsent); id0 = bound(sid, ii)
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
        if bs: ovs.append(dict(kind="badge", startF=F(bs["start"]), durF=F(3.2), text=p["badge"], era=p["era"]))
    for anc, v in E[sid]:
        i = find(sid, anc); t0 = bound(sid, i)
        if first_plan and anc not in ("and here she is", "and here's the calligraphy", "and it starts with", "and somewhere in this last") and t0 < first_plan:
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
    if s.get("g") == "grid100":
        s["files"] = [f"images/as2/grid/p{part}_{sc:02d}.jpg" if os.path.exists(f"public/images/as2/grid/p{part}_{sc:02d}.jpg") else None for part in (1, 2) for sc in range(2, 52)]
    if s.get("yt"):
        m = CL[s["yt"]]; ch = (m.get("channel") or "").strip()
        if ch: ovs.append(dict(kind="src", startF=s["startF"] + 6, durF=min(s["durF"] - 6, 75), text=ch))
    s.pop("a"); s.pop("b"); s.pop("maxdur", None)
assert slots[0]["startF"] == 0 and sum(s["durF"] for s in slots) == TOTALF
props = dict(totalF=TOTALF, slots=slots, overlays=sorted(ovs, key=lambda o: o["startF"]), progress=prog, audio="audio/as2_mix.m4a")
json.dump(props, open("renders/adult-stars-part2.json", "w", encoding="utf-8"), ensure_ascii=False)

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
