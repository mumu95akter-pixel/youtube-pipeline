"""Sentence/phrase timing for "50 Forgotten 90s Supermodels" (script v4, spoken = public/data/vo_script_clean.txt).
Global times come from public/data/vo_words.json (per-scene ASR of the final vo_norm files + the 0.5/0.8/2.0 s gaps).
Script tokens are aligned to the heard tokens with difflib; unmatched tokens are interpolated between known neighbours.

    from sm_align import load
    A = load(); A.sentences["03"] -> [{"text", "start", "end", "i0", "i1"}];  A.tokens["03"] -> [(tok, start, end)]
"""
import difflib, json, re, sys
from functools import lru_cache
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tools"))
from vo_split import norm_words            # noqa: E402  (NFKD accents, num2words years, hyphens)
from gen_vo import sentences                # noqa: E402  (abbreviation-safe sentence split)

DATA = ROOT / "public" / "data"
HEAD = re.compile(r"^\[scene_(\d\d)\]\s*(.*)$", re.M)
# lines that are in the script but deliberately NOT in the audio (user decision 2026-12-12: no "Era four" line, card instead)
UNSPOKEN = {"41": ["Era four. The late-nineties breakouts.", "The yacht race is the very last one."]}


def spoken_scenes():
    raw = (DATA / "vo_script_clean.txt").read_text(encoding="utf-8")
    hs = list(HEAD.finditer(raw)); out = {}
    for i, m in enumerate(hs):
        body = raw[m.end():hs[i + 1].start() if i + 1 < len(hs) else len(raw)]
        paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
        for u in UNSPOKEN.get(m.group(1), []):
            paras = [p.replace(u, "").strip() for p in paras]
        out[m.group(1)] = {"title": m.group(2), "paras": [p for p in paras if p]}
    return out


class Aligned:
    pass


@lru_cache(maxsize=1)
def load():
    vw = json.loads((DATA / "vo_words.json").read_text(encoding="utf-8"))
    A = Aligned()
    A.offsets = {s["scene"][-2:]: s["start"] for s in vw["scenes"]}
    A.durs = {s["scene"][-2:]: s["dur"] for s in vw["scenes"]}
    A.total = vw["total_sec"]; A.sentences, A.tokens = {}, {}
    heard_by = {}
    for w in vw["words"]:
        for t in norm_words(w["word"]):
            heard_by.setdefault(w["scene"][-2:], []).append((t, w["start"], w["end"]))
    for sid, sc in spoken_scenes().items():
        heard = heard_by.get(sid, []); b = [h[0] for h in heard]; off = A.offsets[sid]
        sents, toks = [], []
        for pi, p in enumerate(sc["paras"]):
            for s in sentences(p):
                t = norm_words(s)
                if not t: continue
                sents.append({"text": s, "para": pi, "i0": len(toks), "i1": len(toks) + len(t)}); toks += t
        amap = [None] * len(toks)
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, toks, b, autojunk=False).get_opcodes():
            if op in ("equal", "replace") and j2 > j1:
                for k in range(i2 - i1): amap[i1 + k] = j1 + min(k, j2 - j1 - 1)
        tt = []
        for i in range(len(toks)):
            j = amap[i]
            if j is None:
                prv = next((amap[k] for k in range(i - 1, -1, -1) if amap[k] is not None), None)
                nxt = next((amap[k] for k in range(i + 1, len(toks)) if amap[k] is not None), None)
                tt.append((heard[prv][2] if prv is not None else 0.0, heard[nxt][1] if nxt is not None else A.durs[sid]))
            else: tt.append((heard[j][1], heard[j][2]))
        for s in sents:
            s["start"] = round(off + tt[s["i0"]][0], 3); s["end"] = round(off + tt[s["i1"] - 1][1], 3)
        A.sentences[sid] = sents
        A.tokens[sid] = [(t, off + a, off + e) for t, (a, e) in zip(toks, tt)]
    return A
