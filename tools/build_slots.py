"""beats.json + slot_spec.SPEC -> public/data/slot_map.json + slot_map.md (B1), with rule checks.

Timing: a slot runs from its beat's first word to the next beat's first word. ACT cards sit in the
gap before scenes 02/05/06/09 (≤2.0 s, ending 0.15 s before the first word); the 8 s tail after the
last word is the fade to black. Checks: every beat has a slot; a clip piece never plays longer than
its source range (no freeze/loop/speed change); clip pieces ≤ 8 s; no source second is used twice;
trailer ≤ 4 s; scores (≥80 % of slots 2, no 0); abstract footage ≤ 10 % of runtime.
"""
import json
import os

# Static on-screen cards the user allowed to repeat (same still image, so no "new" footage is implied).
# s09_mexico_cbs 4-18.1: the CBS "KEITH RANIERE / source: NXIVM Corporation" photo card (user, 2026-12-08:
# replaces the "KEITH RANIERE CONVERSATIONS" interview footage in 01-21, 05-04, 05-19, 07-19, 13-03).
REUSE_OK = {"s09_mexico_cbs": (4.0, 18.1)}
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from slot_spec import SPEC  # noqa: E402

DATA = os.path.join(ROOT, "public", "data")
FPS = 30
TAIL = 8.0
ACTS = {"scene_02": "ACT 1 · THE ACTRESS", "scene_05": "ACT 2 · THE STUDENT",
        "scene_06": "ACT 3 · THE MASTER", "scene_09": "ACT 4 · THE WITNESS"}
B = json.load(open(os.path.join(DATA, "beats.json"), encoding="utf-8"))
V = json.load(open(os.path.join(DATA, "vo_words.json"), encoding="utf-8"))
META = json.load(open(os.path.join(ROOT, "out", "allison-mack", "clip_meta.json"), encoding="utf-8"))
SCENE_TITLE = {}
for line in open(os.path.join(ROOT, "scripts", "allison-mack-script-v2.txt"), encoding="utf-8"):
    m = re.match(r"===\s*(scene_\d\d)\.wav\s*:\s*(.+?)\s*===", line)
    if m:
        SCENE_TITLE[m.group(1)] = m.group(2)


def parse_piece(s):
    s = s.strip()
    if s == "=":
        return {"kind": "="}
    k, rest = s[0], s[2:].strip()
    if k == "C":
        key, rng = rest.rsplit(" ", 1)
        a, b = rng.split("-")
        return {"kind": "C", "key": key.strip(), "a": float(a), "b": float(b)}
    if k in "TG":
        ident, _, txt = rest.partition(":")
        return {"kind": k, "id": ident.strip(), "text": txt.strip()}
    if k in "SP":
        return {"kind": k, "query": rest, "status": "pending"}
    raise SystemExit(f"bad piece {s!r}")


def main():
    rows = {}
    for line in SPEC.strip().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = [x.strip() for x in line.split("|")]
        sid, assets, see, score = parts[0], parts[1], parts[2], int(parts[3])
        pieces = [parse_piece(p) for p in re.split(r"\s\+\s", assets)]
        rows[sid] = {"pieces": pieces, "see": see, "score": score}
    errors, warns = [], []
    missing = [b["id"] for b in B if b["id"] not in rows]
    extra = [k for k in rows if k not in {b["id"] for b in B}]
    if missing:
        errors.append(f"beats without a slot: {missing}")
    if extra:
        errors.append(f"slots without a beat: {extra}")

    first = {}
    last_end = {}
    for w in V["words"]:
        first.setdefault(w["scene"], w["gstart"])
        last_end[w["scene"]] = w["gend"]
    order = [s["scene"] for s in V["scenes"]]
    cards = []
    for i, sc in enumerate(order):
        if sc in ACTS:
            ce = first[sc] - 0.15
            cs = max(last_end[order[i - 1]] + 0.2, ce - 2.0)
            cards.append({"scene": sc, "text": ACTS[sc], "start": round(cs, 3), "end": round(ce, 3)})
    card_at = {c["scene"]: c for c in cards}

    slots = []
    for i, b in enumerate(B):
        r = rows.get(b["id"])
        if not r:
            continue
        start, end = b["start"], b["end"]
        nxt_scene = B[i + 1]["scene"] if i + 1 < len(B) else None
        if nxt_scene in card_at and nxt_scene != b["scene"]:
            end = card_at[nxt_scene]["start"]
        if i == len(B) - 1:
            end = b["wend"] + TAIL
        slots.append({"id": b["id"], "scene": b["scene"], "start": round(start, 3), "end": round(end, 3),
                      "f0": round(start * FPS), "f1": round(end * FPS), "words": b["text"], "see": r["see"],
                      "score": r["score"], "pieces": r["pieces"]})

    # resolve "=" (continuation) into one asset spanning several slots, split time between pieces
    uses = {}          # key -> list of (a, b, slot)
    assets = []        # flattened placements
    prev_asset = None
    for s in slots:
        dur = s["end"] - s["start"]
        pcs = s["pieces"]
        n = len(pcs)
        t = s["start"]
        s["placed"] = []
        for j, p in enumerate(pcs):
            pd = dur / n
            if p["kind"] == "=":
                if prev_asset is None:
                    errors.append(f"{s['id']}: '=' with nothing to continue")
                    continue
                prev_asset["end"] = round(t + pd, 3)
                prev_asset["slots"].append(s["id"])
                s["placed"].append(prev_asset["uid"])
            else:
                a = dict(p, start=round(t, 3), end=round(t + pd, 3), slots=[s["id"]], uid=f"{s['id']}.{j + 1}")
                assets.append(a)
                prev_asset = a
                s["placed"].append(a["uid"])
            t += pd
    for a in assets:
        d = a["end"] - a["start"]
        a["dur"] = round(d, 3)
        if a["kind"] == "C":
            m = META.get(a["key"])
            if not m or "window" not in m:
                errors.append(f"{a['uid']}: unknown clip window {a['key']}")
                continue
            w0, w1 = m["window"]
            rng = a["b"] - a["a"]
            if a["a"] < w0 or a["b"] > w1 + 0.01:
                errors.append(f"{a['uid']}: {a['key']} {a['a']}-{a['b']} outside window {w0}-{w1}")
            if d > rng + 0.02:
                errors.append(f"{a['uid']}: {a['key']} plays {d:.2f}s but range is {rng:.2f}s (would freeze)")
            if d > 8.0:
                errors.append(f"{a['uid']}: clip piece {d:.2f}s > 8 s")
            if "trailer" in a["key"] and d > 4.0:
                errors.append(f"{a['uid']}: Smallville trailer {d:.2f}s > 4 s")
            # source in/out actually used: start of the range, for exactly d seconds
            a["in"], a["out"] = a["a"], round(a["a"] + d, 3)
            for (x0, x1, uid) in uses.get(a["key"], []):
                ro = REUSE_OK.get(a["key"])
                if ro and ro[0] <= a["in"] and a["out"] <= ro[1] + 0.01:
                    continue  # static card, repeat allowed by the user
                if a["in"] < x1 - 0.01 and x0 < a["out"] - 0.01:
                    errors.append(f"{a['uid']}: {a['key']} {a['in']}-{a['out']} reuses {x0}-{x1} from {uid}")
            uses.setdefault(a["key"], []).append((a["in"], a["out"], a["uid"]))
        if a["kind"] in "SP" and d > 6.0:
            warns.append(f"{a['uid']}: {a['kind']} {d:.1f}s: needs a second piece or a long stock shot")

    # chosen stock/photo picks (tools/media_fetch.py) and cut clips (tools/cut_clips.py)
    pp = os.path.join(DATA, "picks.json")
    cp = os.path.join(DATA, "clips.json")
    picks = json.load(open(pp, encoding="utf-8")) if os.path.exists(pp) else {}
    clips = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
    for a in assets:
        if a["kind"] in "SP" and a["uid"] in picks:
            pk = picks[a["uid"]]
            a.update(status="chosen", file=pk["file"], pick_score=pk["score"], note=pk["note"])
            for sid in a["slots"]:
                s_ = next(x for x in slots if x["id"] == sid)
                if pk["score"] < s_["score"]:
                    warns.append(f"{sid}: score {s_['score']} -> {pk['score']} after pick ({pk['note']})")
                    s_["score"] = pk["score"]
        if a["kind"] == "C" and a["uid"] in clips and clips[a["uid"]]["in"] == a.get("in"):
            a.update(file=clips[a["uid"]]["file"], offset=clips[a["uid"]]["offset"])

    total = slots[-1]["end"]
    n2 = sum(1 for s in slots if s["score"] == 2)
    n0 = sum(1 for s in slots if s["score"] == 0)
    abstract = sum(a["dur"] for a in assets if a["kind"] == "S" and any(
        next(x for x in slots if x["id"] == sid)["score"] < 2 for sid in a["slots"]))
    kinds = {}
    for a in assets:
        kinds[a["kind"]] = kinds.get(a["kind"], 0) + a["dur"]
    summary = {"slots": len(slots), "score2": n2, "score1": len(slots) - n2 - n0, "score0": n0,
               "pct2": round(100 * n2 / len(slots), 1), "abstract_s": round(abstract, 1),
               "abstract_pct": round(100 * abstract / total, 1), "runtime_s": round(total, 2),
               "frames": round(total * FPS), "seconds_by_kind": {k: round(v, 1) for k, v in sorted(kinds.items())},
               "pending": sum(1 for a in assets if a.get("status") == "pending")}
    json.dump({"fps": FPS, "summary": summary, "cards": cards, "slots": slots, "assets": assets,
               "scene_titles": SCENE_TITLE, "errors": errors, "warnings": warns},
              open(os.path.join(DATA, "slot_map.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    def fmt(t):
        return f"{int(t // 60)}:{t % 60:05.2f}"

    def asset_txt(uid):
        a = next(x for x in assets if x["uid"] == uid)
        if a["kind"] == "C":
            return f"CLIP {a['key']} {a['in']:.1f}-{a['out']:.1f}s"
        if a["kind"] in "TG":
            return f"{'TEXT' if a['kind'] == 'T' else 'GFX'} {a['id']}"
        if a.get("status") == "chosen":
            return f"{'STOCK' if a['kind'] == 'S' else 'PHOTO'} {a['file'].split('/')[-1]} ({a['note']})"
        return f"{'STOCK' if a['kind'] == 'S' else 'PHOTO'} (pending) \"{a['query']}\""

    L = ["# Slot map: Allison Mack", "",
         f"**{summary['slots']} slots · score 2: {n2} ({summary['pct2']}%) · score 1: {summary['score1']} · score 0: {n0} · "
         f"abstract footage {summary['abstract_s']} s ({summary['abstract_pct']}% of {fmt(total)}) · "
         f"stock/photo picks pending: {summary['pending']}**", "",
         "ACT cards: " + "; ".join(f"{c['text']} {fmt(c['start'])}-{fmt(c['end'])}" for c in cards), "",
         "| slot | start-end | words | viewer must SEE | asset type | search query | chosen asset + in/out | score |",
         "|---|---|---|---|---|---|---|---|"]
    for s in slots:
        kinds_ = ", ".join(dict.fromkeys(next(x for x in assets if x["uid"] == u)["kind"] for u in s["placed"]))
        q = "; ".join(next(x for x in assets if x["uid"] == u).get("query", "") for u in s["placed"]
                      if next(x for x in assets if x["uid"] == u).get("query"))
        ch = " + ".join(dict.fromkeys(asset_txt(u) for u in s["placed"]))
        L.append(f"| {s['id']} | {fmt(s['start'])}-{fmt(s['end'])} | {s['words'].replace('|', '/')} | {s['see']} | "
                 f"{kinds_} | {q} | {ch} | {s['score']} |")
    if errors:
        L += ["", "## ERRORS", *[f"- {e}" for e in errors]]
    if warns:
        L += ["", "## Warnings", *[f"- {w}" for w in warns]]
    open(os.path.join(DATA, "slot_map.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(json.dumps(summary, indent=1))
    print(f"{len(errors)} errors, {len(warns)} warnings")
    for e in errors + warns:
        print(" ", e)


if __name__ == "__main__":
    main()
