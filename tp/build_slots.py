"""Resolve tp/spec.py anchors against public/data/vo_words.json -> out/trump-plaza/slot_map.json + slot_map.md, with rule checks."""
import json, re, sys, os
sys.path.insert(0, "tp"); from spec import S
FPS = 30
vo = json.load(open("public/data/vo_words.json"))
scenes = {s["n"]: s for s in vo["scenes"]}
import unicodedata
def norm(w): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii","ignore").decode())
GRADE = {1: "warm", 2: "vintage", 3: "warm", 4: "warm", 5: "golden", 6: "golden", 7: "dark", 8: "dark", 9: "teal", 10: "teal", 11: "warm", 12: "warm"}
rows, pos = [], {}
for i, (sc, anchor, asset, see, score, note, ov) in enumerate(S):
    W = scenes[sc]["words"]; toks = [norm(w["w"]) for w in W]; a = [norm(x) for x in anchor.split()]
    start = pos.get(sc, 0); hit = None
    for j in range(start, len(toks) - len(a) + 1):
        if toks[j:j+len(a)] == a: hit = j; break
    if hit is None: sys.exit(f"anchor not found: scene {sc} '{anchor}' after word {start}")
    pos[sc] = hit + 1
    rows.append(dict(scene=sc, anchor=anchor, asset=asset, see=see, score=score, note=note, ov=ov, w0=hit))
# text + times
for k, r in enumerate(rows):
    W = scenes[r["scene"]]["words"]
    nxt = rows[k+1] if k+1 < len(rows) and rows[k+1]["scene"] == r["scene"] else None
    w1 = nxt["w0"] if nxt else len(W)
    r["text"] = " ".join(w["w"] for w in W[r["w0"]:w1]); r["vo_s"] = W[r["w0"]]["s"]; r["vo_e"] = W[w1-1]["e"]
cards = vo["cards"]
def region_start(sc):  # first visual moment of a scene = end of the card before it (or 0)
    if sc == 1: return 0.0
    prev = [c for c in cards if scenes[sc-1]["offset"] + scenes[sc-1]["dur"] - 0.01 <= c["end"] <= scenes[sc]["offset"] + 0.01]
    return max(c["end"] for c in prev) if prev else round(scenes[sc]["offset"] - 0.3, 3)
def region_end(sc):
    if sc == 12: return vo["total"]
    nxt = [c for c in cards if scenes[sc]["offset"] + scenes[sc]["dur"] - 0.01 <= c["start"] <= scenes[sc+1]["offset"]]
    return min(c["start"] for c in nxt) if nxt else region_start(sc + 1)
slots = []
for k, r in enumerate(rows):
    first = k == 0 or rows[k-1]["scene"] != r["scene"]; last = k+1 == len(rows) or rows[k+1]["scene"] != r["scene"]
    st = region_start(r["scene"]) if first else max(r["vo_s"] - 0.12, slots[-1]["start"] + 0.5)
    r["start"] = round(st, 3)
    if slots and not first: slots[-1]["end"] = r["start"]
    if last: r["end"] = round(region_end(r["scene"]), 3)
    slots.append(r)
# 1s black before "I'm Amuse, this is Senpai."
for k, r in enumerate(slots):
    if r["anchor"].startswith("I'm Amuse, this"):
        slots[k-1]["end"] = round(r["start"] - 1.0, 3)
        slots.insert(k, dict(scene=1, anchor="(black)", asset="black", see="1s black", score=2, note="1s black before the channel line", ov=[], text="", start=round(r["start"]-1.0,3), end=r["start"], vo_s=None, vo_e=None)); break
# end screen: split the last slot so the SENPAI card stays ~4s and the end screen is its own slot
last = slots[-1]; es = round(min(last["start"] + 4.0, last["end"]), 3)
slots.append(dict(scene=12, anchor="(end screen)", asset="px:nyc_dusk#4", see="end screen over New York dusk (20s)", score=2, note="Blue Skies crossfade in, 8s fade out", ov=[], text="", start=es, end=last["end"], vo_s=None, vo_e=None)); last["end"] = es

# ---- merge short beats (< 2.5s) into a neighbour, keeping word sync; punchlines exempt ----
CAP = {"img": 4.2, "yt": 8.0, "px": 6.5, "gfx": 8.0, "quote": 7.5}
def kind(s): return s["asset"].split(":")[0]
def mergeable(s): return kind(s) in CAP
merged_log = []
while True:
    cand = [s for s in slots if mergeable(s) and (s["end"] - s["start"]) < 2.5 and "punch" not in s["note"] and "keep" not in s["note"]]
    if not cand: break
    x = min(cand, key=lambda s: s["end"] - s["start"]); i = slots.index(x); best = None
    for j in (i - 1, i + 1):
        if 0 <= j < len(slots) and slots[j]["scene"] == x["scene"] and mergeable(slots[j]) and "punch" not in slots[j]["note"]:
            n = slots[j]; d = max(n["end"], x["end"]) - min(n["start"], x["start"])
            cap = CAP[kind(x)] if (kind(n) == "img" and kind(x) in ("yt", "px")) else CAP[kind(n)]
            if d <= cap and (best is None or d < best[1]): best = (j, d)
    if best is None: x["note"] += " (kept short: no neighbour fits)"; x["noshort"] = True; cand.remove(x)
    if best is None:
        x["note"] = x["note"].replace("punch", "") + " punch"; continue
    n = slots[best[0]]
    VID = ("yt", "px")
    if kind(n) == "img" and kind(x) in VID and "keep" not in n["note"] and max(n["end"], x["end"]) - min(n["start"], x["start"]) <= CAP[kind(x)]:
        n, x = x, n; i = slots.index(x)          # the moving picture survives, the still becomes an inset
    if kind(n) == "yt" and kind(x) == "yt" and n["asset"].split("@")[0] == x["asset"].split("@")[0] and x["start"] < n["start"]:
        n["asset"] = x["asset"]                  # same source: keep the earlier in-point
    # what the dropped beat contributed
    if kind(x) == "img": n["ov"] = n["ov"] + [f"inset:{x['asset'][4:]}@{x['start']:.3f}-{x['end']:.3f}"]
    if kind(x) == "gfx" and kind(n) == "gfx": n.setdefault("states", [[n["start"], n["asset"][4:]]]); n["states"].append([x["start"], x["asset"][4:]]); n["states"].sort()
    if kind(x) == "quote" and kind(n) == "quote": n["asset"] = n["asset"] + " " + x["asset"][6:] if n["start"] < x["start"] else "quote:" + x["asset"][6:] + " " + n["asset"][6:]
    n["ov"] = n["ov"] + [o + f"@{x['start']:.3f}" for o in x["ov"]]
    if x["start"] < n["start"]: n["text"] = x["text"] + " " + n["text"]; n["see"] = x["see"] + " / " + n["see"]
    else: n["text"] = n["text"] + " " + x["text"]; n["see"] = n["see"] + " / " + x["see"]
    n["start"], n["end"] = min(n["start"], x["start"]), max(n["end"], x["end"]); n["score"] = max(n["score"], x["score"])
    merged_log.append(f"{x['asset']} ({x['text'][:40]}) -> {n['asset']}"); slots.pop(i)
for c in cards:
    slots.append(dict(scene=c.get("scene", 0), anchor=f"({c['kind']})", asset=f"card:{c['kind']}", see=c.get("text", "black"), score=2, note="chapter title" if c["kind"] == "chapter" else c["kind"], ov=[], text="", start=c["start"], end=c["end"], vo_s=None, vo_e=None))
slots.sort(key=lambda s: s["start"])
# ids, frames, types, checks
n = {}; uses = {}; flags = []
for s in slots:
    sc = s["scene"]; n[sc] = n.get(sc, 0) + 1; s["id"] = f"{sc:02d}-{n[sc]:02d}" if s["anchor"][0] != "(" or s["asset"] in ("black",) or s["anchor"] == "(end screen)" else f"card-{s['start']:.0f}"
    s["startF"] = round(s["start"] * FPS); s["durF"] = round(s["end"] * FPS) - s["startF"]; s["dur"] = round(s["durF"] / FPS, 2)
    t = s["asset"].split(":")[0]; s["type"] = {"img": "PHOTO", "yt": "CLIP", "px": "STOCK", "gfx": "GFX", "quote": "QUOTE", "black": "BLACK", "card": "CARD"}[t]
    s["grade"] = GRADE.get(sc, "warm")
    s["abstract"] = "tag:Illustration" in s["ov"] or (t == "px" and s["score"] == 1)
    if t in ("img", "yt", "px"):
        key = s["asset"]
        if t == "yt": key = s["asset"].split("@")[0] + "@" + str(round(float(s["asset"].split("@")[1])))
        uses.setdefault(key, []).append(s["id"])
    f = []
    if t == "yt" and s["dur"] > 8.0: f.append(f"clip {s['dur']}s > 8s")
    if t == "img" and s["dur"] > 4.2: f.append(f"still {s['dur']}s > 4s")
    if t in ("img", "yt", "px", "gfx", "quote") and s["dur"] < 2.45: f.append(f"short {s['dur']}s < 2.5s (punchline)")
    if t in ("gfx", "quote") and s["dur"] > 8.05: f.append(f"graphic {s['dur']}s long")
    if s["score"] == 0: f.append("score 0")
    s["flags"] = f
PX = json.load(open("out/trump-plaza/px_cands.json")); pxid = {}
for s in slots:
    if s["asset"].startswith("px:"):
        k, i = s["asset"][3:].split("#"); c = PX[k]["cands"][int(i)]; s["px"] = c; pxid.setdefault(c["id"], []).append(s["id"])
for k, v in pxid.items():
    if len(v) > 1: flags.append(f"DUPLICATE pexels {k}: {v}")
for k, v in uses.items():
    if len(v) > 1 and k != "img:plaza_dusk_3": flags.append(f"DUPLICATE {k}: {v}")
# three stills in a row
for i in range(len(slots) - 2):
    if all(slots[j]["type"] == "PHOTO" for j in (i, i+1, i+2)): flags.append(f"3 stills in a row at {slots[i]['id']}..{slots[i+2]['id']}")
T = vo["total"]; body = [s for s in slots if s["type"] not in ("CARD", "BLACK")]
cnt = {0: 0, 1: 0, 2: 0}
for s in body: cnt[s["score"]] += 1
absr = sum(s["dur"] for s in body if s["abstract"])
rt = {}
for s in slots: rt[s["type"]] = rt.get(s["type"], 0) + s["dur"]
summary = dict(merged=merged_log, total=T, slots=len(body), score=cnt, pct2=round(100*cnt[2]/len(body),1), abstract_s=round(absr,1), abstract_pct=round(100*absr/T,1), runtime={k: round(v,1) for k,v in rt.items()}, flags=flags,
               short=[s["id"] for s in slots if any(x.startswith("short") for x in s["flags"])], long=[(s["id"], s["flags"]) for s in slots if any(not x.startswith("short") for x in s["flags"])])
json.dump({"summary": summary, "slots": slots}, open("out/trump-plaza/slot_map.json", "w"), indent=1)
def tc(t): return f"{int(t//60)}:{t%60:05.2f}"
md = ["| slot | start-end | exact words | must SEE | type | asset / query | score | notes |", "|---|---|---|---|---|---|---|---|"]
for s in slots: md.append(f"| {s['id']} | {tc(s['start'])}-{tc(s['end'])} | {s['text']} | {s['see']} | {s['type']} | {s['asset']} | {s['score']} | {s['note']} {'; '.join(s['flags'])} |")
open("out/trump-plaza/slot_map.md", "w", encoding="utf-8").write("\n".join(md))
print(json.dumps(summary, indent=1))
