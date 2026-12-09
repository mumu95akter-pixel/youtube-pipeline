"""Sentence/phrase timing for "50 More Adult Film Stars (Part 2)".

The SPOKEN script = the v2 script with [VERIFY] tags removed and "CUT IF UNVERIFIED:" prefixes stripped
(the user kept those lines in the audio, 2026-12-09), minus scene_07's spoken "Cut if unverified." which was cut.
Times are global seconds on the VO timeline (scene offsets + 0.5 s gaps) from public/data/vo_words.json.

    from as2_align import load, find
    A = load(); A.sentences["03"] -> [{"text", "start", "end", "i0", "i1"}]
    find(A, "mayor of Rome") -> (scene, start, end)
"""
import difflib
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_vo as G  # noqa: E402

DATA = G.DATA


def spoken_scenes():
    raw = G.SCRIPT.read_text(encoding="utf-8")
    heads = list(G.HEADING.finditer(raw))
    out = {}
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(raw)
        paras = []
        for p in re.split(r"\n\s*\n", raw[m.end():end]):
            p = p.strip()
            if not p:
                continue
            if p.startswith("CUT IF UNVERIFIED:"):
                p = p[len("CUT IF UNVERIFIED:"):].strip()
            p = re.sub(r"\s*\[VERIFY(?::[^\]]*)?\]", "", p)
            p = re.sub(r"[ \t]+", " ", p).strip()
            if p:
                paras.append(p)
        out[m.group(1)] = {"title": m.group(2), "paras": paras}
    return out


class Aligned:
    pass


@lru_cache(maxsize=1)
def load():
    words = json.loads((DATA / "vo_words.json").read_text(encoding="utf-8"))
    tr = json.loads((DATA / "vo_transcripts.json").read_text(encoding="utf-8"))
    off = {s["scene"]: s["start"] for s in words["scenes"]}
    dur = {s["scene"]: s["dur"] for s in words["scenes"]}
    A = Aligned()
    A.offsets, A.durs, A.total = off, dur, words["total"]
    A.sentences, A.tokens = {}, {}
    for sid, sc in spoken_scenes().items():
        heard = [tuple(x) for x in tr[sid]["words"]]
        if sid == "20":
            heard = [h for h in heard if h[1] < 27.6]  # Whisper hallucination after the audio ends
        b = [h[0] for h in heard]
        sents, toks = [], []
        for pi, p in enumerate(sc["paras"]):
            for si, s in enumerate(G.sentences(p)):
                t = G.norm_words(s)
                sents.append({"text": s, "para": pi, "first_in_para": si == 0, "i0": len(toks), "i1": len(toks) + len(t)})
                toks += t
        sm = difflib.SequenceMatcher(None, toks, b, autojunk=False)
        amap = [None] * len(toks)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op in ("equal", "replace"):
                for k in range(i2 - i1):
                    j = j1 + min(k, j2 - j1 - 1) if j2 > j1 else None
                    if j is not None:
                        amap[i1 + k] = j
        # fill gaps by interpolation between known neighbours
        tok_times = []
        for i in range(len(toks)):
            j = amap[i]
            if j is None:
                prv = next((amap[k] for k in range(i - 1, -1, -1) if amap[k] is not None), None)
                nxt = next((amap[k] for k in range(i + 1, len(toks)) if amap[k] is not None), None)
                st = heard[prv][2] if prv is not None else 0.0
                en = heard[nxt][1] if nxt is not None else dur[sid]
                tok_times.append((st, en))
            else:
                tok_times.append((heard[j][1], heard[j][2]))
        for s in sents:
            s["start"] = round(off[sid] + tok_times[s["i0"]][0], 3)
            s["end"] = round(off[sid] + tok_times[s["i1"] - 1][1], 3)
        A.sentences[sid] = sents
        A.tokens[sid] = [(t, off[sid] + a, off[sid] + e) for t, (a, e) in zip(toks, tok_times)]
    return A


def find(A, phrase, scene=None):
    """First occurrence of phrase (normalized) -> (scene, start, end) global seconds."""
    q = G.norm_words(phrase)
    for sid in ([scene] if scene else sorted(A.tokens)):
        t = [x[0] for x in A.tokens[sid]]
        for i in range(len(t) - len(q) + 1):
            if t[i:i + len(q)] == q:
                return sid, A.tokens[sid][i][1], A.tokens[sid][i + len(q) - 1][2]
    raise KeyError(phrase)


def sentence_of(A, sid, t):
    for s in A.sentences[sid]:
        if s["start"] - 0.05 <= t <= s["end"] + 0.05:
            return s
    return min(A.sentences[sid], key=lambda s: abs(s["start"] - t))


def pauses(A, min_len=0.35):
    """Speech pauses (global start, end) incl. the 0.5 s scene gaps."""
    out = []
    allt = [x for sid in sorted(A.tokens) for x in A.tokens[sid]]
    for (_, _, e), (_, s2, _) in zip(allt, allt[1:]):
        if s2 - e >= min_len:
            out.append((e, s2))
    return out
