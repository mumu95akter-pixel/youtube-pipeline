"""spec.py + beats.json + public/data/timeline.json -> out/warren-buffett/slot_map.json / slot_map.md, with rule checks (R1 R3 R4 R5, T2 no-go)."""
import json, re, sys, unicodedata
sys.path.insert(0, "videos/warren-buffett")
from spec import A
O = "out/warren-buffett"; FPS = 30
TL = json.load(open("public/data/timeline.json", encoding="utf-8"))
beats = {b["id"]: b for b in json.load(open(f"{O}/beats.json", encoding="utf-8"))}
vo = json.load(open("public/data/vo_words.json", encoding="utf-8")); SCW = {s["scene"]: s["words"] for s in vo["scenes"]}
GW = {}
for w in TL["words"]: GW.setdefault(w["scene"], []).append(w)
def norm(w): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())
# C2/C3/C5/C6 no-go ranges (out/warren-buffett/clip_timings.md): death banners, Epstein photos, wrong figures, AI imagery
NOGO = {"0wS4rEr92oc": [(0, 9.4), (13.2, 360)], "m96G5i9xoXs": [(0, 250)], "pgG8RIt7nXo": [(0, 1404)], "Yc-sZnsW_1U": [(0, 22), (78, 100), (190, 210), (284, 316)],
        "y08LYTSN2CM": [(0, 60)], "iRfB9Tuwnjc": [(0, 210)], "9-iTKZFoapk": [(0, 294)], "EZWZmOKAjHI": [(0, 12), (32, 44), (72, 92), (158, 175)], "SzsiPXLwCBI": [(240, 251)]}
rows = []
for anchor, asset, see, score, note, ov in A:
    bid, _, sub = anchor.partition("+"); b = beats[bid]; sc = int(bid[:2]); i0 = b["w0"]
    if sub:
        a = [norm(x) for x in sub.split()]; t = [norm(w["w"]) for w in SCW[sc]]
        i0 = next((j for j in range(b["w0"], len(t)) if t[j:j+len(a)] == a), None)
        if i0 is None: sys.exit(f"sub-anchor not found: {anchor}")
    rows.append(dict(scene=sc, anchor=anchor, asset=asset, see=see, score=score, note=note, ov=list(ov), w0=i0))
for k in range(1, len(rows)):
    p, r = rows[k-1], rows[k]
    if r["scene"] == p["scene"] and r["w0"] <= p["w0"]: sys.exit(f"anchors out of order: {p['anchor']} -> {r['anchor']}")
for k, r in enumerate(rows):
    W = GW[r["scene"]]; nxt = rows[k+1] if k+1 < len(rows) and rows[k+1]["scene"] == r["scene"] else None
    w1 = nxt["w0"] if nxt else len(W)
    r["text"] = " ".join(w["w"] for w in W[r["w0"]:w1]); r["start"] = round(W[r["w0"]]["s"] - 0.12, 3)
# ---- fixed items: cards, bites ----
fixed = []
for c in TL["cards"]:
    fixed.append(dict(scene=c["scene"], anchor=f"({c['kind']})", asset={"chapter": "pre:chapter", "black": "black", "final_hold": "card:final", "endscreen": "gfx:endscreen"}[c["kind"]],
                      see={"chapter": f"chapter card: {c.get('text','')} (pre-rendered, blurred still, ledger figure)", "black": "1 s black", "final_hold": "final card holds: portrait + line, 1 s longer than any card", "endscreen": "SENPAI end screen 20 s, Clean Soul 35%, 8 s fade"}[c["kind"]],
                      score=2, note=c["kind"], ov=[], text=c.get("text", ""), start=c["start"], end=c["end"], fixed=True))
for b in TL["inserts"]:
    a0 = round(b["start"] - 0.2, 3); e0 = round(b["end"] + 0.2, 3)
    fixed.append(dict(scene=b["scene"] if "scene" in b else 1, anchor="(bite)", asset=(f"gfx:quote={b['line']}|{b['who']}|{b['src']}" if b.get("pic") == "quote" else f"yt:{b['vid']}@{b['a'] - 0.2:.2f}"), see=f"🔊 {b['who']} ({b['src']}): \"{b['line']}\"" + (" over our quote card (audio only)" if b.get("pic") == "quote" else ""), score=2,
                      note=f"bite {b['dur']:.2f}s; VO paused; music ducked to 8%; -16 LUFS", ov=[], text="", start=a0, end=e0, fixed=True, bite=dict(key=b["key"], vid=b["vid"], a=b["a"], b=b["b"], dur=b["dur"], at=b["start"])))
fixed.sort(key=lambda f: f["start"])
# ---- VO slots: [start_i, start_{i+1}) minus fixed intervals; pieces after a fixed item continue the host (clip in-point advanced) ----
bounds = [r["start"] for r in rows] + [TL["total"]]
slots = []
for k, r in enumerate(rows):
    s0, s1 = r["start"], bounds[k+1]
    cuts = [f for f in fixed if f["end"] > s0 and f["start"] < s1]
    pos = s0; first = True; played = 0.0
    for f in cuts + [None]:
        e = f["start"] if f else s1
        if e - pos > (0.05 if first else 1.0):          # continuation pieces under 1 s are dropped (neighbours stretch)
            p = dict(r, start=round(pos, 3), end=round(e, 3), cont=not first)
            if not first:
                p["text"] = ""; p["ov"] = []
                if p["asset"].startswith("yt:"): v, i = p["asset"][3:].split("@"); p["asset"] = f"yt:{v}@{float(i) + played:.2f}"
            slots.append(p); first = False; played += e - pos
        if f: pos = max(pos, f["end"])
slots += fixed; slots.sort(key=lambda s: s["start"])
# fill gaps: extend the next VO slot backward (clip in-point moves back too), else the previous one forward
for k in range(len(slots) - 1):
    a, b = slots[k], slots[k+1]
    gap = round(b["start"] - a["end"], 3)
    if gap > 0.001:
        if not b.get("fixed"):
            if b["asset"].startswith("yt:"): v, i = b["asset"][3:].split("@"); b["asset"] = f"yt:{v}@{max(0.0, float(i) - gap):.2f}"
            b["start"] = a["end"]
        else: a["end"] = b["start"]
    elif gap < -0.001: sys.exit(f"overlap {a['anchor']} {b['anchor']} {gap}")
# ---- checks ----
flags = []; uses = {}; ytuse = {}
def kind(s): return s["asset"].split(":")[0]
for s in slots:
    d = round(s["end"] - s["start"], 3); s["dur"] = d; k = kind(s)
    if k == "img" and d > 4.0 + 1e-3: flags.append(f"R3 still > 4 s: {s['anchor']} {s['asset']} {d:.2f}s")
    if k in ("yt", "px") and not s.get("bite") and d > 8.0 + 1e-3: flags.append(f"R4 muted clip > 8 s: {s['anchor']} {s['asset']} {d:.2f}s")
    m = re.search(r"clipend:([\d.]+)", s["note"])
    if m and k == "yt":
        i = float(s["asset"].split("@")[1])
        if i + d > float(m.group(1)) + 0.05: flags.append(f"clipend passed: {s['anchor']} plays to {i+d:.1f}s, limit {m.group(1)}")
    if k == "yt":
        v, i = s["asset"][3:].split("@"); i = float(i); j = i + d
        for a0, a1 in NOGO.get(v, []):
            if i < a1 and j > a0 and not s.get("bite"): flags.append(f"T2/T4 no-go range used: {s['anchor']} {v} {i:.1f}-{j:.1f}")
        for (pi, pj, pa) in ytuse.get(v, []):
            if i < pj - 0.1 and j > pi + 0.1 and "R6ok" not in s["note"] and not s.get("cont"): flags.append(f"R5 overlapping clip range: {s['anchor']} & {pa} ({v} {i:.1f}-{j:.1f})")
        ytuse.setdefault(v, []).append((i, j, s["anchor"]))
    if k in ("img", "px") and not s.get("cont"):
        if s["asset"] in uses and "R6ok" not in s["note"]: flags.append(f"R5 duplicate asset: {s['asset']} ({uses[s['asset']]} & {s['anchor']})")
        uses.setdefault(s["asset"], s["anchor"])
vos = [s for s in slots if not s.get("fixed") and not s.get("cont")]
n2 = sum(s["score"] == 2 for s in vos); n0 = sum(s["score"] == 0 for s in vos)
vod = sum(s["dur"] for s in slots if not s.get("fixed"))
absd = sum(s["dur"] for s in slots if "abstract" in s["note"])
stats = dict(slots=len(slots), vo_slots=len(vos), score2=n2, score2_pct=round(100*n2/len(vos), 1), score1=len(vos)-n2-n0, score0=n0,
             abstract_s=round(absd, 1), abstract_pct=round(100*absd/vod, 1), total=TL["total"], bites=len(TL["inserts"]))
if stats["score2_pct"] < 80: flags.append(f"R1 score-2 share {stats['score2_pct']}% < 80%")
if n0: flags.append(f"R1 {n0} slots scored 0")
if stats["abstract_pct"] > 10: flags.append(f"R1 abstract {stats['abstract_pct']}% > 10%")
for s in slots: s["f0"] = round(s["start"] * FPS); s["f1"] = round(s["end"] * FPS)
json.dump(dict(stats=stats, flags=flags, slots=slots), open(f"{O}/slot_map.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
def ts(x): return f"{int(x//60)}:{x%60:05.2f}"
L = ["# Warren Buffett: slot map", "", f"Total {ts(TL['total'])} ({TL['frames']} frames). {stats}", "", "## Auto-flags", ""] + [f"- {f}" for f in flags or ["none"]] + [""]
sc = None
for s in slots:
    if s["scene"] != sc and not s.get("fixed") or (s["anchor"] == "(chapter)"):
        pass
    if s["scene"] != sc: sc = s["scene"]; L += ["", f"## Scene {sc:02d}", "", "| time | dur | anchor | asset | score | what you see | VO | notes |", "|---|---|---|---|---|---|---|---|"]
    L.append(f"| {ts(s['start'])} | {s['dur']:.2f} | {s['anchor']}{' (cont.)' if s.get('cont') else ''} | `{s['asset']}` | {s['score']} | {s['see']} | {s['text'][:90]} | {s['note']} {' '.join(s['ov'])} |")
open(f"{O}/slot_map.md", "w", encoding="utf-8").write("\n".join(L))
print(json.dumps(stats)); print("\n".join(flags) or "no flags")
