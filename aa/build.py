"""plan + vo_words + media -> renders/adult-actresses.json (Remotion props) + out/.../slot_map.json/.md. All cuts in frames (round(sec*30)).
Per entry (R3): NUMBER beat ("Number N.") -> ID CARD (name..age, min 3.0 s, age count-up lands on the spoken age) -> plan slots (THEN/NOW chips,
badge, fact chips, name labels, source tags). Slot boundaries sit in speech pauses (<=0.12 s before the anchor word, never mid-word).
Inserts (01 black, 18 black + silent Asia cards, 33 silent card) and cards (title, era, black) are carved in with priority."""
import json, os, re, sys, unicodedata, math, random
sys.path.insert(0, "aa")
from plan import E, REHOOK, HOOKS, SUBS
from people import PEOPLE, ERA
from picks import PX
FPS = 30; O = "out/adult-actresses-then-vs-now"
vo = json.load(open("public/data/vo_words.json", encoding="utf-8")); SC = {s["n"]: s for s in vo["scenes"]}; T = vo["total"]
CLIPS = json.load(open(f"{O}/clips_cut.json")); PXU = json.load(open(f"{O}/px_used.json")); MUS = json.load(open(f"{O}/music.json"))
SFX = json.load(open(f"{O}/sfx.json")); IMGL = json.load(open(f"{O}/image_ledger.json", encoding="utf-8"))
PP = {p["scene"]: p for p in PEOPLE}
def F(t): return int(round(t * FPS))
def norm(w): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower().replace("’", "'")).encode("ascii", "ignore").decode())
def find(sc, phrase, after=0.0, must=True):
    W = SC[sc]["words"]; t = [norm(w["w"]) for w in W]; p = [norm(x) for x in phrase.split() if norm(x)]
    for i in range(len(t)):
        if t[i:i+len(p)] == p and W[i]["s"] >= after - 1e-6: return i
    if must: raise SystemExit(f"anchor not found: scene {sc}: '{phrase}' after {after:.2f}")
    return None
def bound(sc, i):   # cut point just before word i, inside the pause
    W = SC[sc]["words"]; s = W[i]["s"]
    if i == 0: return s - 0.05
    gap = s - W[i-1]["e"]; return s - min(0.12, max(0.0, gap / 2))
img = lambda n: f"images/aa/{n}.jpg"
has = lambda n: os.path.exists(f"public/images/aa/{n}.jpg")
clipfile = {v["scene"] * 1000 + i: None for i, v in enumerate(CLIPS.values())}
CLIP = {vid: m for vid, m in CLIPS.items()}
def px_name(spec):
    k, _, i = spec.partition("#"); i = int(i) if i else PX[k]; return f"aa_{k}_{i}"
NUMW = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
        "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30,
        "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70}
def num_of(w):
    parts = re.sub(r"[^a-z\-]", "", w.lower()).split("-")
    if not parts or not all(p in NUMW for p in parts): return None
    return sum(NUMW[p] for p in parts)

slots, ovs, sfx, ledger = [], [], [], []
def slot(sc, a, b, kind, **kw): slots.append(dict(scene=sc, a=round(a, 3), b=round(b, 3), kind=kind, **kw))
def ov(kind, t0, dur, **kw): ovs.append(dict(kind=kind, startF=F(t0), durF=max(1, F(t0 + dur) - F(t0)), **kw))
def fx(name, t0, vol, dur=None, rate=1.0, **kw):
    if name in SFX: sfx.append(dict(file=SFX[name]["file"], startF=F(t0), durF=F(dur or 2.5), vol=vol, rate=rate, name=name, **kw))
def bed(name, a, b, vol):
    if name in SFX and b - a > 0.3: sfx.append(dict(file=SFX[name]["file"], startF=F(a), durF=F(b) - F(a), vol=vol, rate=1.0, name=name, loop=True, fadeF=15))

def visual(sc, v):
    """plan visual -> slot fields"""
    p = PP.get(sc)
    if v == "P:then": return dict(type="photo", file=img(f"p{sc:02d}_then"), role="THEN")
    if v == "P:now":
        if p and p["priv"]: return dict(type="gfx", g="priv", photo=img(f"p{sc:02d}_now_private"), name=p["name"])
        if has(f"p{sc:02d}_now"): return dict(type="photo", file=img(f"p{sc:02d}_now"), role="NOW")
        return dict(type="photo", file=img(f"p{sc:02d}_then"), role="THEN")
    if v == "PRIV": return dict(type="gfx", g="priv", photo=None if sc == 35 else img(f"p{sc:02d}_now_private"), name=p["name"])
    if v.startswith("O:"):
        n = f"obj_{v[2:]}"
        if not has(n): raise SystemExit(f"missing object image {n} (scene {sc})")
        return dict(type="photo", file=img(n), obj=True)
    if v.startswith("X:"):
        n = px_name(v[2:]); m = PXU.get(n)
        if not m: raise SystemExit(f"missing pexels {n} (scene {sc})")
        return dict(type="video", file=m["file"], handleF=0, maxdur=min(5.0, m["dur"] - 0.1), stock=True)
    if v.startswith("C:"):
        m = CLIP[v[2:]]; return dict(type="video", file=m["file"], handleF=F(m["handle"]), maxdur=m["src_out"] - m["src_in"], yt=v[2:])
    if v.startswith("T:"):
        t, _, sub = v[2:].partition("|"); return dict(type="gfx", g="ktext", title=t, sub=sub)
    return dict(type="gfx", g=v.lower())

# ---------------- cards / inserts (fixed) ----------------
fixed = []
for c in vo["cards"]:
    if c["kind"] == "video_title": fixed.append(dict(a=c["start"], b=c["end"] + 0.0, type="gfx", g="video_title", scene=1))
    if c["kind"] == "black": fixed.append(dict(a=c["start"] - 0.1, b=c["end"] + 0.1, type="black", scene=c["scene"]))
for x in vo["inserts"]:
    g = {"black before sign-on": "black", "black before Loop 1 payoff": "black"}.get(x["label"])
    if g: fixed.append(dict(a=x["start"], b=x["end"], type="black", scene=x["scene"]))
    elif x["label"].startswith("silent Asia"): fixed.append(dict(a=x["start"], b=x["end"], type="gfx", g="asia", scene=18))
    elif x["label"].startswith("silent card"): fixed.append(dict(a=x["start"], b=x["end"], type="gfx", g="vicparl", scene=33))

# ---------------- per-scene slots ----------------
TRANS = ["push", "wipe", "dissolve", "numcut"]
for sc in range(1, 53):
    S0 = SC[sc]["offset"]; S1 = S0 + SC[sc]["dur"]; W = SC[sc]["words"]; e = E[sc]; p = PP.get(sc)
    nxt = SC[sc + 1]["offset"] if sc < 52 else T
    # scene end extends through the breath to the next scene's start (cards carve over it)
    end_all = nxt
    pieces = []   # (start, visual-dict, anchor text)
    if p:
        era_line = sc in (2, 11, 25, 38)
        ni = find(sc, "number") if sc != 51 else find(sc, "and number fifty")
        name0 = p["name"].split()[0]; nm = find(sc, name0, after=W[ni]["s"])
        if era_line:
            pe = next(c for c in vo["cards"] if c["kind"] == "pre_era" and c["scene"] == sc)
            title, sub, _ = ERA[p["era"]]
            pieces.append((pe["start"], dict(type="gfx", g="era", title=title, sub=sub, era=p["era"]), "era card"))
            fx("whoosh_fast", pe["end"] - 0.1, 0.18, 1.5)
        if sc != 51:
            pieces.append((bound(sc, ni), dict(type="gfx", g="number", n=p["n"], era=p["era"]), f"Number {p['n']}"))
            if sc not in (49,): fx("whoosh_soft", bound(sc, ni), 0.3, 1.5, rate=round(2 ** (random.Random(sc).uniform(-2, 2) / 12), 3))
        # ID card: name .. first plan anchor (min 3.0 s); age count-up lands on the spoken age word
        first_anchor = e["v"][0][0] if not e["v"][0][0].startswith("and number") else e["v"][1][0]
        fa = find(sc, first_anchor, after=W[nm]["s"])
        id0 = bound(sc, nm); id1 = bound(sc, fa)
        if id1 - id0 < 3.0: id1 = id0 + 3.0
        agew = next((w for w in W[nm:fa] if num_of(w["w"]) == p["age_n"] or (num_of(w["w"]) and abs(num_of(w["w"]) - p["age_n"]) <= 1)), None)
        age_t = (agew["e"] if agew else id0 + 1.6)
        nophoto = sc == 35   # user: Teagan Presley - no photo anywhere, name card only
        idv = dict(type="gfx", g="idcard", name=p["name"], born=p["born"], age=p["age"], age_n=p["age_n"], loc=p["loc"], chip=p["chip"], era=p["era"],
                   then=None if nophoto else img(f"p{sc:02d}_then"), now=None if nophoto else (img(f"p{sc:02d}_now_private") if p["priv"] else img(f"p{sc:02d}_now") if has(f"p{sc:02d}_now") else None),
                   priv=bool(p["priv"]), ageF=F(age_t) - F(id0))
        if sc == 51:
            lp = find(sc, "and number fifty"); pieces.append((bound(sc, lp), dict(type="gfx", g="loop3"), "Loop 3 callback"))
        pieces.append((id0, idv, "ID card"))
        ov("src", id0 + 0.6, 2.0, text="Born: Wikipedia, IMDb")
        for k in range(6): fx("tick", age_t - 0.8 + k * 0.13, 0.05, 0.3)
        plan_v = [x for x in e["v"] if not x[0].startswith("and number")]
        for k, (anc, v) in enumerate(plan_v):
            if anc.startswith("@INS"): continue
            i = find(sc, anc, after=W[fa]["s"] - 0.01 if k == 0 else 0)
            t0 = max(bound(sc, i), id1 if k == 0 else 0)
            vd = visual(sc, v)
            if anc.startswith("then") or anc == first_anchor and vd.get("role") == "THEN": vd["chip"] = "THEN"
            if anc.startswith("now"): vd["chip"] = "NOW"
            if v == "PRIV" and anc == "now": vd["chip"] = "NOW"
            pieces.append((t0, vd, anc))
    else:
        for anc, v in e["v"]:
            i = find(sc, anc); pieces.append((bound(sc, i) if i else S0, visual(sc, v), anc))
        if sc == 1: pieces[0] = (0.0, pieces[0][1], pieces[0][2])
    pieces.sort(key=lambda x: x[0])
    for k, (t0, vd, anc) in enumerate(pieces):
        t1 = pieces[k + 1][0] if k + 1 < len(pieces) else end_all
        if t1 - t0 < 0.05: continue
        slot(sc, t0, t1, vd.pop("type"), anchor=anc, **vd)
    # overlays from the plan
    after = SC[sc]["words"][0]["s"]
    if "B" in e:
        kw, text = e["B"]; nw = find(sc, "now", must=False); i = find(sc, kw, after=(W[nw]["s"] if nw is not None else after), must=False)
        if i is not None: ov("badge", W[i]["s"], 3.0, text=text, scene=sc); fx("chime", W[i]["s"] + 0.05, 0.07, 2.0)
    for kw, text in e.get("CH", []):
        i = find(sc, kw, must=False)
        if i is not None: ov("chip", W[i]["s"], 2.6, text=text)
    for kw, name, role in e.get("N", []):
        i = find(sc, kw, must=False)
        if i is not None: ov("name", W[i]["s"], 3.0, text=name, role=role)
    for kw, text in e.get("S", []):
        i = find(sc, kw, must=False)
        if i is not None: ov("src", W[i]["s"] + 0.3, 2.0, text=text)
    for kw, text in e.get("K", []):
        i = find(sc, kw, must=False)
        if i is not None: ov("ktext", W[i]["s"], 3.6, text=text)

# carve fixed cards/inserts over the scene slots
def carve(slots, fx_):
    out = []
    for s in slots:
        if s["b"] <= fx_["a"] or s["a"] >= fx_["b"]: out.append(s); continue
        if s["a"] < fx_["a"] - 0.05: out.append(dict(s, b=fx_["a"]))
        if s["b"] > fx_["b"] + 0.05:
            r = dict(s, a=fx_["b"])
            if r["kind"] == "video" and "handleF" in r: r["handleF"] = r["handleF"] + F(fx_["b"] - s["a"]) if r.get("yt") else r["handleF"]
            out.append(r)
    out.append(dict(scene=fx_["scene"], a=fx_["a"], b=fx_["b"], kind=fx_["type"], anchor="(insert/card)", **{k: v for k, v in fx_.items() if k not in ("a", "b", "type", "scene")}))
    return sorted(out, key=lambda x: x["a"])
for f_ in fixed: slots = carve(slots, f_)

# split over-long slots: clips end at their length (then the entry's photo continues), stills max ~4.2 s (alternate then/now/object)
out = []
for s in slots:
    L = s["b"] - s["a"]; sc = s["scene"]; p = PP.get(sc)
    if s["kind"] == "video" and L > s.get("maxdur", 99):
        cut = s["a"] + s["maxdur"]; out.append(dict(s, b=cut))
        alt = (img(f"p{sc:02d}_now") if p and has(f"p{sc:02d}_now") and not p["priv"] else img(f"p{sc:02d}_then")) if p else None
        if alt: out.append(dict(scene=sc, a=cut, b=s["b"], kind="photo", file=alt, anchor=s["anchor"] + " (cont.)"))
        else: out.append(dict(scene=sc, a=cut, b=s["b"], kind="gfx", g="ktext", title="", sub="", anchor="(cont.)"))
        continue
    if s["kind"] == "photo" and L > 5.0 and p:
        n = math.ceil(L / 4.2); step = L / n; files = [s["file"]]
        for cand in (img(f"p{sc:02d}_then"), img(f"p{sc:02d}_now")):
            if cand != s["file"] and os.path.exists("public/" + cand) and not (p["priv"] and cand.endswith("_now.jpg")): files.append(cand)
        for k in range(n): out.append(dict(s, a=s["a"] + k * step, b=s["a"] + (k + 1) * step, file=files[k % len(files)], move=["in", "panR", "out", "panL"][k % 4],
                                           chip=s.get("chip") if k == 0 else None))
        continue
    out.append(s)
slots = out
# montage / grid payloads (01/52 callback montage may reuse assets, R7)
MON = [c for c in ("cU08bnCNAEA", "bruDG_bRW1w", "j8k3sScz1-0", "ckjsu_vc6V4", "NS2pJcfPLco", "b1pjA7lW7Hk", "9YfubdHYYkE", "gLWjedddfDs") if c in CLIP]
mi = 0
for s in slots:
    if s.get("g", "").startswith("montage"):
        n = max(1, min(3, int((s["b"] - s["a"]) / 2.2)))
        s["clips"] = [dict(file=CLIP[MON[(mi + k) % len(MON)]]["file"], handleF=F(CLIP[MON[(mi + k) % len(MON)]]["handle"])) for k in range(n)]; mi += n
    if s.get("g") == "grid":
        G = [(50, "A law student"), (11, "A winemaker"), (4, "A PhD"), (28, "A Bollywood star"), (16, "A sports radio host"), (12, "Novelists & painters")]
        s["files"] = [img(f"p{k:02d}_now") for k, _ in G]; s["labels"] = [l for _, l in G]
    if s.get("g") == "grid50":
        s["files"] = [None if p["scene"] == 35 else img(f"p{p['scene']:02d}_now_private") if p["priv"] else img(f"p{p['scene']:02d}_now") if has(f"p{p['scene']:02d}_now") else img(f"p{p['scene']:02d}_then") for p in PEOPLE]
# frames + transitions + moves
for k, s in enumerate(slots):
    s["startF"] = F(s["a"]); s["durF"] = max(1, F(s["b"]) - F(s["a"])); s["id"] = f"s{k:04d}"
    if s["kind"] == "photo" and "move" not in s: s["move"] = ["in", "panR", "out", "panL"][k % 4]
    if s.get("g") == "number": s["trans"] = TRANS[(s["n"] - 1) % 4]
# no holes, no overlaps (a previous scene's tail that runs into the next scene's first slot is trimmed; zero-length leftovers dropped)
slots.sort(key=lambda s: (s["startF"], 0 if s["scene"] > 0 else 1))
for a, b in zip(slots, slots[1:]):
    if b["startF"] != a["startF"] + a["durF"]: a["durF"] = b["startF"] - a["startF"]
slots = [s for s in slots if s["durF"] > 0]
merged = []
for s in slots:   # no flash frames: a slot under 0.5 s is absorbed by its neighbour (blacks stay)
    if merged and s["durF"] < 15 and s["kind"] != "black" and merged[-1]["kind"] != "black": merged[-1]["durF"] += s["durF"]
    else: merged.append(s)
slots = merged
for k, s in enumerate(slots): s["id"] = f"s{k:04d}"
assert all(s["durF"] > 0 for s in slots), [s for s in slots if s["durF"] <= 0][:3]

# ---------------- global overlays ----------------
# era re-hooks (on-screen only) and retention hooks; key-phrase subtitles; THEN/NOW chips come with the slots
for sc, text in REHOOK.items():
    t = (SC[sc]["offset"] + SC[sc]["dur"] - 1.6) if sc == 10 else next(c for c in vo["cards"] if c["kind"] == "pre_era" and c["scene"] == sc)["end"] + 0.1
    ov("hook", t, 2.0, text=text)
for t, text in HOOKS: ov("hook", t, 1.5, text=text)
for sc, phrase in SUBS:
    i = find(sc, phrase, must=False)
    if i is not None:
        W = SC[sc]["words"]; j = i + len(phrase.split()) - 1; ov("sub", W[i]["s"], max(1.6, W[j]["e"] - W[i]["s"] + 0.4), text=" ".join(w["w"] for w in W[i:j+1]).strip(" .,"))
# progress bar: entry k (1..50) active from its number beat
prog = sorted([dict(n=s["n"], startF=s["startF"]) for s in slots if s.get("g") == "number"] +
              [dict(n=50, startF=s["startF"]) for s in slots if s.get("g") == "loop3" and s["scene"] == 51][:1], key=lambda x: x["startF"])
# ---------------- audio: VO segments, music, sfx beds ----------------
voice = []
for s in vo["scenes"]:
    for g in s["segments"]:
        voice.append(dict(file=f"audio/aa_n/scene_{s['n']:02d}.wav", startF=F(g["at"]), fromF=F(g["from"]), durF=max(1, F(g["at"] + g["len"]) - F(g["at"]))))
music = [dict(file=t["file"], name=t["name"], startF=F(t["start"]), durF=F(t["end"]) - F(t["start"]), fadeInF=F(t["fadeIn"]), fadeOutF=F(t["fadeOut"]),
              keys=[[k[0], k[1] / 100 * 2.0] for k in t["keys"]]) for t in MUS["tracks"]]
for s in slots:
    a, b = s["startF"] / FPS, (s["startF"] + s["durF"]) / FPS; f = s.get("file", "")
    if "radio" in f or "siriusxm" in f: fx("static", a + 0.05, 0.2, 0.6); bed("room_radio", a, b, 0.2)
    if "law_library" in f or "courtroom" in f: bed("room_court", a, b, 0.2)
    if "wine_pour" in f: fx("clink", a + 0.6, 0.12, 1.5)
    if s["scene"] in range(2, 11) and s["kind"] == "photo" and not s.get("obj"): bed("vinyl", a, b, 0.14)
    if s.get("yt") == "a1nlCAE62ng": bed("arena", a, b, 0.22)
    if s.get("g") == "passed": fx("stamp", a + 0.2, 0.22, 1.5); fx("paper", a + 0.15, 0.1, 1.0)
    if s.get("g") == "ballot": fx("ballot", a + 1.4, 0.2, 1.5)
music_cut = None
props = dict(totalF=F(T), slots=slots, overlays=sorted(ovs, key=lambda o: o["startF"]), voice=voice, music=music, sfx=sfx, progress=prog)
os.makedirs("renders", exist_ok=True)
json.dump(props, open("renders/adult-actresses.json", "w", encoding="utf-8"), ensure_ascii=False)
# slot map (R1) for review
SM = []
for s in slots:
    W = [w for sc_ in [SC[s["scene"]]] for w in sc_["words"] if s["a"] - 0.01 <= w["s"] < s["b"]]
    asset = s.get("file") or s.get("g") or s["kind"]
    SM.append(dict(id=s["id"], scene=s["scene"], start=round(s["a"], 2), end=round(s["b"], 2), words=" ".join(w["w"] for w in W), kind=s["kind"], asset=asset, anchor=s.get("anchor", "")))
json.dump(SM, open(f"{O}/slot_map.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print("slots", len(slots), "overlays", len(ovs), "sfx", len(sfx), "voice", len(voice), "music", len(music), "totalF", F(T))
