"""Resolve jdn/spec.py against beats + public/data/vo_words.json -> out/jaden-smith/slot_map.json + slot_map.md (with rule checks)."""
import json, re, sys, os, unicodedata
sys.path.insert(0, "jdn")
from spec import A
S_ = list(A)
FPS = 30; O = "out/jaden-smith"
vo = json.load(open("public/data/vo_words.json", encoding="utf-8")); beats = {b["id"]: b for b in json.load(open(f"{O}/beats.json"))}
scenes = {s["n"]: s for s in vo["scenes"]}
def norm(w): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())
GRADE = {1: "dark_pink", 2: "noir_gold", 3: "golden", 4: "coldblue", 5: "bright", 6: "bright", 7: "warmdoc", 8: "paris", 9: "dark_to_warm"}
STILL_MAX = {}
BITE_OV = {"r7isb4Cu6Xc": ["tag:The Pursuit of Happyness · 2006", "src:Columbia Pictures"],
          "L8SDaFtfP00": ["src:The Ellen Show", "sub:\"Everything at his house is free.\""],
          "upEzjd_yYtY": ["tag:Camp Flog Gnaw · Nov 2018", "src:Blurred Culture", "sub:\"Tyler's my [bleep] boyfriend.\""],
          "YtN4Yn4f7-4": ["name:Christian Louboutin|Founder, Christian Louboutin", "src:Christian Louboutin", "sub:\"Suddenly I thought, Jaden, I thought of you.\""],
          "u1_EvuzJKK0": ["src:ABC 10 News"]}
# bite-specific picture rules
BITE_NOTE = {"u1_EvuzJKK0": "picfix:19.35-21.3 (ABC shows both faces in one frame before 19.35s and from 21.4s: only its FICTION card 19.35-21.3 is shown; the rest is covered by our recreated verdict card while ABC audio continues)",
             "upEzjd_yYtY": "bleep:13.64-14.40 (swear)", "r7isb4Cu6Xc": "scene sound only, no dialogue; normal speed"}
rows = []
for anchor, asset, see, score, note, ov in S_:
    bid, _, sub = anchor.partition("+"); b = beats[bid]; sc = b["scene"]; W = scenes[sc]["words"]
    i0 = b["w0"]  # beats are built once from the timeline WITHOUT bite pauses; anchor by word index
    if sub:
        a = [norm(x) for x in sub.split()]; toks = [norm(w["w"]) for w in W]
        hit = next((j for j in range(i0, len(W)) if toks[j:j+len(a)] == a), None)
        if hit is None: sys.exit(f"sub-anchor not found: {anchor}")
        i0 = hit
    rows.append(dict(scene=sc, anchor=anchor, asset=asset, see=see, score=score, note=note, ov=list(ov), w0=i0))
for i in range(1, len(rows)):
    p, r = rows[i-1], rows[i]
    if r["scene"] == p["scene"] and r["w0"] <= p["w0"]: sys.exit(f"anchors out of order: {p['anchor']} -> {r['anchor']}")
for k, r in enumerate(rows):
    W = scenes[r["scene"]]["words"]
    nxt = rows[k+1] if k+1 < len(rows) and rows[k+1]["scene"] == r["scene"] else None
    w1 = nxt["w0"] if nxt else len(W)
    r["text"] = " ".join(w["w"] for w in W[r["w0"]:w1]); r["vo_s"] = W[r["w0"]]["s"]; r["vo_e"] = W[w1-1]["e"]
cards = [c for c in vo["cards"] if c["kind"] != "file"]
def region_start(sc):
    if sc == 1: return 0.0
    prev = [c for c in cards if scenes[sc-1]["offset"] + scenes[sc-1]["dur"] - 0.01 <= c["end"] <= scenes[sc]["offset"] + 0.01]
    return max(c["end"] for c in prev) if prev else round(scenes[sc]["offset"] - 0.3, 3)
def region_end(sc):
    if sc == 9: return vo["total"]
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
# 1s black before "I'm Amuse, this is Senpai." (uses the inserted 1s gap: see jdn/align.py INSERTS)
for k, r in enumerate(slots):
    if r["anchor"] == "01-18":
        ins = next(x for x in vo["inserts"] if x["label"].startswith("black"))
        b0 = ins["start"]; r["start"] = ins["end"]; slots[k-1]["end"] = b0
        slots.insert(k, dict(scene=1, anchor="(black)", asset="black", see="1s black", score=2, note="1s black before the channel line", ov=[], text="", start=b0, end=r["start"], vo_s=None, vo_e=None)); break
last = slots[-1]; es = round(vo["end_screen_start"], 3)
slots.append(dict(scene=9, anchor="(end screen)", asset="gfx:endscreen", see="SENPAI end card (20s), Blue Skies up to 35%, 8s fade", score=2, note="", ov=[], text="", start=es, end=last["end"], vo_s=None, vo_e=None)); last["end"] = es
# 🔊 dialogue bites: each sits in its own inserted VO pause (jdn/align.py) as a separate clip slot; the slot it interrupts resumes after it
for ins in vo.get("inserts", []):
    if not ins["label"].startswith("bite:"): continue
    vid_in, dur = ins["label"][5:].rsplit(":", 1); vid, cin = vid_in.split("@"); a, b = ins["start"], ins["end"]
    k = next(i for i, s in enumerate(slots) if s["start"] <= a + 1e-6 < s["end"])
    host = slots[k]; tail = None
    if host["end"] > b + 1.0:
        tail = dict(host, ov=[], start=b, end=host["end"], text="", note=(host["note"] + " (continues after the bite)").strip(), cont=True)
        if tail["asset"].startswith("yt:"):
            v, i0 = tail["asset"][3:].split("@"); tail["asset"] = f"yt:{v}@{float(i0) + (a - host['start']):.2f}"
    if not tail and k + 1 < len(slots) and slots[k+1]["start"] < b + 1.0 and host["end"] > b - 0.01: slots[k+1]["start"] = b
    host["end"] = a
    bite = dict(scene=host["scene"], anchor="(bite)", asset=f"yt:{vid}@{float(cin) - 0.2:.2f}", see=f"🔊 dialogue bite ({float(dur):.1f}s), own voice, VO paused, music ducked to -30 dB",
                score=2, note=("bite; Whisper-confirmed line; " + BITE_NOTE.get(vid, "")).strip("; "), ov=BITE_OV.get(vid, []), text="", start=a, end=b, vo_s=None, vo_e=None, bite=dict(id=vid, i=float(cin), dur=float(dur)))
    slots[k+1:k+1] = [bite] + ([tail] if tail else [])
def kind(s): return s["asset"].split(":")[0]
def fam(s): return s["asset"].split("=")[0].split("+")[0]
for s in slots:
    import re as _re
    m = _re.search(r"sync:([\d.]+)@(\S+)", s["note"])
    if m and s["asset"].startswith("yt:"):
        src_t, word = float(m.group(1)), m.group(2); W = scenes[s["scene"]]["words"]
        wt = next(w["s"] for w in W if norm(w["w"]) == norm(word) and w["s"] >= s["start"])
        s["asset"] = s["asset"].split("@")[0] + f"@{src_t - (wt - s['start']):.2f}"
for k, s in enumerate(slots):
    m = _re.search(r"clipend:([\d.]+)", s["note"])
    if m and s["asset"].startswith("yt:"):
        new_end = round(s["start"] + float(m.group(1)) - float(s["asset"].split("@")[1]), 3)
        if new_end < s["end"]: s["end"] = new_end; slots[k+1]["start"] = new_end
# ---- consecutive states of one graphic family become one slot (one graphic animating, with states) ----
STATEFUL = ("gfx:split28", "gfx:xstack", "gfx:kinetic", "gfx:lamytl", "gfx:razzie", "gfx:fakestack", "gfx:checklist", "gfx:list", "gfx:folders", "gfx:piles", "gfx:lens3d", "gfx:checklist", "gfx:goldenratio", "gfx:medchart", "gfx:buccal", "gfx:hyal", "gfx:tweets", "gfx:split",
            "gfx:bars", "gfx:kylie", "gfx:viralpost", "gfx:jltl", "gfx:surgeons", "gfx:alts", "gfx:verdict", "gfx:stampgrid", "gfx:close", "gfx:evidence", "gfx:masseter",
            "gfx:rumor", "gfx:kidman", "gfx:features", "gfx:ask", "gfx:compare", "gfx:locked", "gfx:asps", "gfx:avgface", "gfx:tease", "gfx:social")
merged_log = []
i = 0
while i < len(slots) - 1:
    a, b = slots[i], slots[i+1]
    if kind(a) == "gfx" and fam(a) == fam(b) and fam(a) in STATEFUL and a["scene"] == b["scene"] and not (fam(a) == "gfx:lens3d" and a["scene"] != 2):
        a.setdefault("states", [[a["start"], a["asset"][4:]]]); a["states"].append([b["start"], b["asset"][4:]])
        a["end"] = b["end"]; a["text"] += " " + b["text"]; a["see"] += " / " + b["see"]; a["ov"] += [o + f"@{b['start']:.3f}" for o in b["ov"]]
        a["note"] = (a["note"] + " " + b["note"]).strip(); merged_log.append(f"state {b['asset']} -> {a['asset']}"); slots.pop(i + 1); continue
    i += 1
# ---- file-page / claim-page states (same star) also chain ----
i = 0
while i < len(slots) - 1:
    a, b = slots[i], slots[i+1]
    pa, pb = a["asset"].split("+")[0], b["asset"].split("+")[0]
    if kind(a) == "gfx" and pa == pb and (pa.startswith("gfx:filepage") or pa.startswith("gfx:claimpage")):
        a.setdefault("states", [[a["start"], a["asset"][4:]]]); a["states"].append([b["start"], b["asset"][4:]])
        a["end"] = b["end"]; a["text"] += " " + b["text"]; a["see"] += " / " + b["see"]; a["ov"] += [o + f"@{b['start']:.3f}" for o in b["ov"]]; slots.pop(i + 1); continue
    i += 1
for c in cards:
    slots.append(dict(scene=c.get("scene", 0), anchor=f"({c['kind']})", asset=f"card:{c['kind']}", see=c.get("text", "black"), score=2,
                      note="chapter title" if c["kind"] == "chapter" else c["kind"], ov=[], text="", start=c["start"], end=c["end"], vo_s=None, vo_e=None))
slots.sort(key=lambda s: s["start"])
n = {}; uses = {}; flags = []
ALLOW_DUP = set()
for s in slots:
    sc = s["scene"]; n[sc] = n.get(sc, 0) + 1
    s["id"] = f"{sc:02d}-{n[sc]:02d}" if (s["anchor"][0] != "(" or s["asset"] == "black" or s["anchor"] in ("(end screen)", "(bite)")) else f"card-{s['start']:.0f}"
    s["startF"] = round(s["start"] * FPS); s["durF"] = round(s["end"] * FPS) - s["startF"]; s["dur"] = round(s["durF"] / FPS, 2)
    t = kind(s)
    s["type"] = {"img": "PHOTO", "yt": "CLIP", "px": "STOCK", "gfx": "GFX", "quote": "QUOTE", "black": "BLACK", "card": "CARD"}[t]
    s["grade"] = GRADE.get(sc, "warm")
    s["abstract"] = t == "px" and s["score"] == 1
    if t in ("img", "px") and not s.get("cont"): uses.setdefault(s["asset"], []).append(s["id"])
    if t == "yt":
        vid, ins = s["asset"][3:].split("@"); s["yt"] = vid; s["in"] = float(ins)
    f = []
    if t == "yt" and s["dur"] > 8.0: f.append(f"clip {s['dur']}s > 8s")
    if t == "yt" and "tease" in s["note"] and s["dur"] > 3.05: f.append(f"tease {s['dur']}s > 3s")
    if t == "img" and s["dur"] > STILL_MAX.get(sc, 4.2): s["reframe"] = True
    if t == "img" and s["dur"] > 2 * STILL_MAX.get(sc, 4.2): f.append(f"still {s['dur']}s > 2 looks")
    if t == "px" and s["dur"] > 8.0: f.append(f"stock {s['dur']}s > 8s")
    if t in ("img", "yt", "px") and s["dur"] < 2.95: f.append(f"short {s['dur']}s < 3s")
    if t in ("gfx", "quote") and s["dur"] > 12.05: f.append(f"graphic {s['dur']}s long")
    if s["score"] == 0: f.append("score 0")
    s["flags"] = f
# yt overlap (same source + overlapping window) = duplicate, except R7 callbacks/teases
yts = [s for s in slots if s["type"] == "CLIP"]
for i, a in enumerate(yts):
    for b in yts[i+1:]:
        if a["yt"] == b["yt"] and a["in"] < b["in"] + b["dur"] and b["in"] < a["in"] + a["dur"]:
            ok = any(x in (a["note"] + b["note"]) for x in ("R7",)) or a.get("cont") or b.get("cont")
            if not ok: flags.append(f"DUPLICATE clip window {a['yt']} {a['id']} / {b['id']}")
for k, v in uses.items():
    if len(v) > 1 and k not in ALLOW_DUP: flags.append(f"DUPLICATE {k}: {v}")
for i in range(len(slots) - 2):
    if all(slots[j]["type"] == "PHOTO" for j in (i, i+1, i+2)): flags.append(f"3 stills in a row at {slots[i]['id']}..{slots[i+2]['id']}")
T = vo["total"]; body = [s for s in slots if s["type"] not in ("CARD", "BLACK")]
cnt = {0: 0, 1: 0, 2: 0}
for s in body: cnt[s["score"]] += 1
absr = sum(s["dur"] for s in body if s["abstract"]); rt = {}
for s in slots: rt[s["type"]] = rt.get(s["type"], 0) + s["dur"]
summary = dict(total=T, slots=len(body), score=cnt, pct2=round(100*cnt[2]/len(body),1), abstract_s=round(absr,1), abstract_pct=round(100*absr/T,1),
               runtime={k: round(v,1) for k,v in rt.items()}, flags=flags, merged=merged_log,
               short=[s["id"] for s in slots if any(x.startswith("short") for x in s["flags"])], long=[(s["id"], s["flags"]) for s in slots if any(not x.startswith("short") for x in s["flags"])])
json.dump({"summary": summary, "slots": slots}, open(f"{O}/slot_map.json", "w"), indent=1)
def tc(t): return f"{int(t//60)}:{t%60:05.2f}"
md = ["| slot | start-end | exact words | must SEE | type | asset | score | notes |", "|---|---|---|---|---|---|---|---|"]
for s in slots: md.append(f"| {s['id']} | {tc(s['start'])}-{tc(s['end'])} | {s['text']} | {s['see']} | {s['type']} | {s['asset']} | {s['score']} | {s['note']} {'; '.join(s['flags'])} |")
open(f"{O}/slot_map.md", "w", encoding="utf-8").write("\n".join(md))
print(json.dumps({k: v for k, v in summary.items() if k != "merged"}, indent=1))
