"""Steps 1b, 1d, 1e, 1f: clean script, align the Whisper words to it, cut the voiceover into scene WAVs, check.

    py -3.14 videos/supermodels-90s/vo_split.py            # everything (cuts into public/audio/vo/)
    py -3.14 videos/supermodels-90s/vo_split.py --no-cut   # reports only
Defaults: public/audio/v2.wav + public/data/v2_words.json. The source WAV is only ever READ.
Retakes (same words said twice in a row) are removed automatically, keeping the LAST take, cutting only in
silence; a removal is only applied if the scene's script match does not get worse.
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np
import soundfile as sf
from num2words import num2words

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
SCRIPT = SCRIPTS / "90s-supermodels-then-now-script-v4.txt"
DATA = ROOT / "public/data"
VO = ROOT / "public/audio/vo"
HEADING = re.compile(r"^=== (scene_(\d\d))\.wav : (.+?) ===\s*$", re.M)
LEAD = TRAIL = 0.3
FADE = 0.05

SPECIFIC = [
    ("scene_25", "Number twenty-four. Daniela Peštová, fifty-six, from Teplice"),
    ("scene_41", "Era four. The late-nineties breakouts. The yacht race is the very last one."),
    ("scene_42", "This one survived."),
]

TEST_LINES = [
    ("scene_02", "The Wall Street Journal called the first Asian supermodel", "v3: beauty-pageant winner"),
    ("scene_21", "first Vogue cover in thirty-one years", "v3: Instagram account"),
    ("scene_24", "Born Free Foundation", "v3: yoga"),
    ("scene_51", "damaged rudder", "not in v3"),
]


# ---------------------------------------------------------------- text
def parse(path):
    raw = path.read_text(encoding="utf-8")
    heads = list(HEADING.finditer(raw))
    scenes = {}
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(raw)
        body = raw[m.end():end]
        body = re.sub(r"\s*\[VERIFY(?::[^\]]*)?\]", "", body)
        paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
        paras = [p for p in paras if not p.upper().startswith("CUT")]
        scenes[m.group(1)] = {"title": m.group(3), "text": "\n\n".join(paras)}
    return scenes, raw[:heads[0].start()] if heads else raw


def _num(tok):
    t = tok.replace(",", "").replace("$", "")
    m = re.fullmatch(r"'?(\d+)s", t)
    if m:  # 90s, 1990s
        n = int(m.group(1))
        w = num2words(n, to="year") if n >= 1000 else num2words(n)
        w = w.split()
        last = w[-1]
        w[-1] = last[:-1] + "ies" if last.endswith("y") else last + "s"
        return " ".join(w)
    m = re.fullmatch(r"(\d+)(st|nd|rd|th)", t)
    if m:
        return num2words(int(m.group(1)), to="ordinal")
    m = re.fullmatch(r"(\d+)%?", t)
    if m:
        n = int(m.group(1))
        w = num2words(n, to="year") if 1900 <= n <= 2099 and len(t.rstrip("%")) == 4 else num2words(n)
        w = w.replace("thousand and ", "thousand ")
        return w + (" percent" if t.endswith("%") else "")
    m = re.fullmatch(r"(\d+)\.(\d+)", t)
    if m:
        return num2words(float(t))
    return tok


def norm_words(text):
    s = unicodedata.normalize("NFKD", text)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = s.replace("&", " and ").replace("’", "'").replace("–", " ").replace("—", " ").replace("-", " ")
    toks = []
    for tok in s.split():
        if re.search(r"\d", tok):
            tok = _num(tok.strip(".,!?;:\"()"))
        tok = tok.replace("-", " ")
        toks.extend(tok.split())
    out = []
    for t in toks:
        t = re.sub(r"[^a-z0-9]", "", t)
        if t:
            out.append(t)
    return out


def similar(a, b):
    return a == b or difflib.SequenceMatcher(None, a, b).ratio() >= 0.5


def align(script_toks, heard_toks):
    """Monotonic match script idx -> heard idx. Exact blocks first, then fuzzy 1:1 inside replace blocks."""
    sm = difflib.SequenceMatcher(None, script_toks, heard_toks, autojunk=False)
    m = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                m[i1 + k] = j1 + k
        elif tag == "replace":
            # greedy monotonic fuzzy pairing (names: Pestova ~ Peshtova)
            jj = j1
            for i in range(i1, i2):
                for j in range(jj, min(j2, jj + 3)):
                    if similar(script_toks[i], heard_toks[j]):
                        m[i] = j
                        jj = j + 1
                        break
    return m


def runs(flags, minlen):
    out, start = [], None
    for i, f in enumerate(flags + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            if i - start >= minlen:
                out.append((start, i))
            start = None
    return out


# ---------------------------------------------------------------- audio
SIL_DB = -45.0


def silence_cut(audio, sr, lo, hi):
    """Cut inside real silence between lo (prev word end) and hi (next word start).
    Takes the FIRST silent run >= 0.12 s (so an unrecognised 'Number' before the next word stays in the next
    scene), cut at its middle. Returns (t, run_len) or (None, 0) if there's no real silence."""
    w = int(0.01 * sr)
    a0, b0 = int(lo * sr), int(hi * sr)
    seg = audio[a0:b0]
    n = len(seg) // w
    if n < 3:
        return None, 0.0
    db = 20 * np.log10(np.sqrt((seg[:n * w].astype(np.float64).reshape(n, w) ** 2).mean(1)) + 1e-9)
    quiet = list(db < SIL_DB)
    for s, e in runs(quiet, 12):
        return lo + (s + e) / 2 * 0.01, (e - s) * 0.01
    best = runs(quiet, 3)
    if best:
        s, e = max(best, key=lambda r: r[1] - r[0])
        return lo + (s + e) / 2 * 0.01, (e - s) * 0.01
    return None, 0.0


def quiet_point(audio, sr, t, lo, hi):
    """Quietest 20 ms point near t, constrained to [lo, hi] (the gap between words)."""
    if hi - lo < 0.04:
        return t
    a = max(lo, t - 0.25)
    b = min(hi, t + 0.25)
    seg = audio[int(a * sr):int(b * sr)]
    win = int(0.02 * sr)
    if len(seg) < win * 2:
        return t
    e = np.convolve(seg.astype(np.float64) ** 2, np.ones(win) / win, mode="valid")
    # prefer the middle: small penalty for distance from t
    pos = np.arange(len(e)) / sr + a + win / 2 / sr
    score = e / (e.max() + 1e-12) + 0.05 * np.abs(pos - t) / 0.25
    return float(pos[int(np.argmin(score))])


def rms_db(audio, sr, t, w=0.01):
    seg = audio[max(0, int((t - w) * sr)):int((t + w) * sr)].astype(np.float64)
    return 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9) if len(seg) else -120


def scene_check(st, sw, hdr_toks, s0):
    """Compare one scene's heard words with its script. Returns a dict (times relative to s0)."""
    ht, hs = [], []
    for wi, w in enumerate(sw):
        for t in norm_words(w["word"]):
            ht.append(t)
            hs.append(wi)
    mm = align(st, ht)
    hit = set(mm.values())
    miss = runs([i not in mm for i in range(len(st))], 3)
    extra = runs([j not in hit for j in range(len(ht))], 4)
    speech = (sw[-1]["end"] - sw[0]["start"]) if sw else 0
    wpm = len(ht) / (speech / 60) if speech > 0 else 0
    sil = [(sw[i]["end"] - s0, sw[i + 1]["start"] - s0) for i in range(len(sw) - 1)
           if sw[i + 1]["start"] - sw[i]["end"] > 1.5]
    # retakes: (a) an unmatched heard run (2+ words) repeated right after/before it;
    #          (b) any 4-gram heard twice that the script doesn't have twice
    retakes = []  # (gram, word index of take 1 start, word index of take 2 start)
    seen = set()
    for a_, b_ in runs([j not in hit for j in range(len(ht))], 2):
        L = b_ - a_
        g = tuple(ht[a_:b_])
        for o in (b_, a_ - L):
            other = ht[o:o + L] if o >= 0 else []
            if len(other) == L and difflib.SequenceMatcher(None, list(g), other).ratio() >= 0.8 and g not in seen:
                x, y = sorted((a_, o))
                retakes.append((g, hs[x], hs[y]))
                seen.add(g)
    sg = [tuple(st[i:i + 4]) for i in range(len(st) - 3)]
    grams = {}
    for j in range(len(ht) - 3):
        g = tuple(ht[j:j + 4])
        if g in grams and j - grams[g] >= 4 and sg.count(g) < 2 and g not in seen \
                and not any(set(g) <= set(r) for r, _, _ in retakes):
            retakes.append((g, hs[grams[g]], hs[j]))
            seen.add(g)
        grams.setdefault(g, j)
    extra_txt = []
    for a_, b_ in extra:
        seg = ht[a_:b_]
        tag = ""
        if any(x in ("scene", "wav") for x in seg):
            tag = " [heading?]"
        elif sum(x in hdr_toks for x in seg) >= len(seg) / 2:
            tag = " [header text?]"
        extra_txt.append(f"@{sw[hs[a_]]['start'] - s0:.1f}s \"{' '.join(seg)}\"{tag}")
    extra_spans = [(hs[a_], hs[b_ - 1], ht[a_:b_]) for a_, b_ in extra]
    return {"extra_spans": extra_spans, "n": len(st), "matched": len(mm), "pct": 100 * len(mm) / max(1, len(st)),
            "miss": [" ".join(st[a_:b_]) for a_, b_ in miss], "extra": extra_txt, "wpm": wpm,
            "sil": [f"{x:.1f}-{y:.1f}s" for x, y in sil], "retakes": retakes}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-cut", action="store_true")
    ap.add_argument("--src", default="public/audio/v2.wav")
    ap.add_argument("--words", default="public/data/v2_words.json")
    a = ap.parse_args()
    SRC = ROOT / a.src
    src_name = Path(a.src).name

    scenes, header = parse(SCRIPT)
    assert len(scenes) == 52, len(scenes)
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "vo_script_clean.json").write_text(json.dumps({k: v["text"] for k, v in scenes.items()},
                                                          ensure_ascii=False, indent=1), encoding="utf-8")
    (DATA / "vo_script_clean.txt").write_text(
        "\n\n".join(f"[{k}] {v['title']}\n{v['text']}" for k, v in scenes.items()) + "\n", encoding="utf-8")

    W = json.loads((ROOT / a.words).read_text(encoding="utf-8"))
    words = W["words"]
    heard, hsrc = [], []
    for wi, w in enumerate(words):
        for t in norm_words(w["word"]):
            heard.append(t)
            hsrc.append(wi)
    stoks, sscene = [], []
    keys = list(scenes)
    for k in keys:
        for t in norm_words(scenes[k]["text"]):
            stoks.append(t)
            sscene.append(k)
    first_idx = {k: sscene.index(k) for k in keys}
    last_idx = {k: len(sscene) - 1 - sscene[::-1].index(k) for k in keys}
    M = align(stoks, heard)

    # ---- scene starts (as heard-token indices)
    starts, warn, absent, notes = {}, {}, set(), {}
    for k in keys:
        if not any(i in M for i in range(first_idx[k], last_idx[k] + 1)):
            absent.add(k)
            warn[k] = "NOT IN THE RECORDING (no words of this scene heard); no file cut"
    for k in keys[1:]:
        if k in absent:
            continue
        i0 = first_idx[k]
        found = None
        for off in range(0, 12):
            if i0 + off in M and sscene[i0 + off] == k:
                found = (off, M[i0 + off])
                break
        if found is None:
            warn[k] = "first words not found; placed by alignment"
            later = [M[i] for i in range(i0, last_idx[k] + 1) if i in M]
            found = (99, later[0] if later else None)
        off, j = found
        if off > 0:
            pk = [x for x in keys[:keys.index(k)] if x not in absent]
            prevk = pk[-1]
            prev = [M[i] for i in range(first_idx[prevk], last_idx[prevk] + 1) if i in M]
            jprev = max(prev) if prev else j - 1
            if off == 1 and stoks[i0] == "number":
                notes[k] = "Whisper merged 'Number' into the numeral (speech before the numeral is in this scene)"
            else:
                warn.setdefault(k, f"first {off} script word(s) not matched exactly")
            j = min(j, jprev + 1)
        starts[k] = hsrc[j]
    order = [starts[k] for k in keys[1:] if k in starts]
    if order != sorted(order) or len(set(order)) != len(order):
        print("ERROR: scene starts out of order", order)
        sys.exit(2)

    audio, sr = sf.read(str(SRC), dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    total = len(audio) / sr

    def cut_before(wi, floor=0.0):
        """A cut point in real silence before word wi (never inside a word). Returns (t, note)."""
        prev_end = words[wi - 1]["end"] if wi > 0 else 0.0
        nxt = words[wi]["start"]
        gap = nxt - prev_end
        note = ""
        t, run = silence_cut(audio, sr, max(prev_end, floor), nxt)
        if t is None or run < 0.12:
            t2, run2 = silence_cut(audio, sr, max(prev_end, floor), min(words[wi]["end"], nxt + 0.6))
            if t2 is not None and run2 >= 0.12:
                t, run = t2, run2
                note = f"Whisper gap {gap:.2f}s; cut in real silence ({run:.2f}s) before the onset"
        if t is None:
            t = nxt - 0.05
            note = f"no silence in gap ({gap:.2f}s): cut 0.05 s before first word"
        elif run < 0.15:
            t = nxt - 0.05 if gap < 0.15 else t
            note = f"short silence {run:.2f}s"
        return max(t, floor), note

    # ---- cut points
    cut = {"scene_01": max(0.0, words[0]["start"] - LEAD)}
    for k in keys[1:]:
        if k in absent:
            continue
        cut[k], n_ = cut_before(starts[k])
        if n_:
            notes[k] = (notes[k] + "; " + n_) if k in notes else n_
    end_all = min(total, words[-1]["end"] + TRAIL)
    present = [k for k in keys if k not in absent]
    bounds = {}
    for n, k in enumerate(present):
        bounds[k] = (cut[k], cut[present[n + 1]] if n + 1 < len(present) else end_all)

    def words_in(s, e, removed=()):
        return [w for w in words if s <= (w["start"] + w["end"]) / 2 < e
                and not any(x <= (w["start"] + w["end"]) / 2 < y for x, y in removed)]

    # ---- check + automatic retake removal (keep the LAST take)
    hdr_toks = set(norm_words(header)) - set(stoks)
    removed, retake_log, checks = {}, {}, {}
    for k in keys:
        st = norm_words(scenes[k]["text"])
        if k in absent:
            checks[k] = scene_check(st, [], hdr_toks, 0.0)
            continue
        s, e = bounds[k]
        sw = words_in(s, e)
        c = scene_check(st, sw, hdr_toks, s)
        rem, log = [], []
        for g, i1, i2 in c["retakes"]:
            w1, w2 = sw[i1], sw[i2]
            gi1, gi2 = words.index(w1), words.index(w2)
            t1 = s if words[gi1 - 1]["end"] <= s else cut_before(gi1, floor=s)[0]
            t2 = cut_before(gi2, floor=t1)[0]
            trial = rem + [(t1, t2)]
            c2 = scene_check(st, words_in(s, e, trial), hdr_toks, s)
            heard_out = " ".join(w["word"] for w in words_in(t1, t2))
            if t2 > t1 and c2["matched"] >= c["matched"] and len(c2["miss"]) <= len(c["miss"]):
                rem = trial
                log.append(f"CUT take 1 {t1 - s:.2f}-{t2 - s:.2f}s \"{heard_out}\" (kept take 2 @{t2 - s:.2f}s)")
            else:
                log.append(f"NOT cut (would lose script words): \"{heard_out}\" @{t1 - s:.2f}s")
        # false starts: an EXTRA run that is said again (properly) within the next ~40 heard words
        for i1, i2, toks in c["extra_spans"]:
            g1, g2 = words.index(sw[i1]), words.index(sw[i2])
            after = [t for w in words[g2 + 1:g2 + 40] for t in norm_words(w["word"])]
            L = len(toks)
            best = max((difflib.SequenceMatcher(None, toks, after[j:j + L]).ratio()
                        for j in range(max(1, len(after) - L + 1))), default=0)
            if best < 0.8:
                continue
            t1 = s if words[g1 - 1]["end"] <= s else cut_before(g1, floor=s)[0]
            t2 = min(e, cut_before(g2 + 1, floor=t1)[0]) if g2 + 1 < len(words) else e
            trial = rem + [(t1, t2)]
            c2 = scene_check(st, words_in(s, e, trial), hdr_toks, s)
            heard_out = " ".join(w["word"] for w in words_in(t1, t2))
            if t2 > t1 and c2["matched"] >= c["matched"]:
                rem = trial
                log.append(f"CUT false start {t1 - s:.2f}-{t2 - s:.2f}s \"{heard_out}\" (said again right after)")
        if rem:
            removed[k] = rem
            c = scene_check(st, words_in(s, e, rem), hdr_toks, s)
            c["retakes"] = []
        retake_log[k] = log
        checks[k] = c

    # ---- speech the transcript doesn't cover (Whisper drops) over 0.8 s
    w10 = int(0.01 * sr)
    nfr = len(audio) // w10
    db = 20 * np.log10(np.sqrt((audio[:nfr * w10].astype(np.float64).reshape(nfr, w10) ** 2).mean(1)) + 1e-9)
    speech = db > -35
    cov = np.zeros(nfr, bool)
    for w in words:
        cov[max(0, int((w["start"] - 0.3) * 100)):int((w["end"] + 0.3) * 100)] = True
    unc = np.where(speech & ~cov)[0]
    groups = []
    for i in unc:
        if groups and i - groups[-1][1] <= 50:
            groups[-1][1] = i
        else:
            groups.append([i, i])
    uncovered = [(g0 / 100, g1 / 100) for g0, g1 in groups if (g1 - g0) >= 80]

    # ---- cut files
    if not a.no_cut:
        VO.mkdir(parents=True, exist_ok=True)
        for old in VO.glob("scene_*.wav"):
            old.unlink()
        for k in present:
            s, e = bounds[k]
            keep, cur = [], s
            for x, y in sorted(removed.get(k, [])):
                keep.append((cur, x))
                cur = y
            keep.append((cur, e))
            d = sum(y - x for x, y in keep)
            parts = "".join(f"[0:a]atrim=start={x:.4f}:end={y:.4f},asetpts=PTS-STARTPTS[p{i}];"
                            for i, (x, y) in enumerate(keep))
            fc = (parts + "".join(f"[p{i}]" for i in range(len(keep))) +
                  f"concat=n={len(keep)}:v=0:a=1,afade=t=in:st=0:d={FADE},"
                  f"afade=t=out:st={d - FADE:.4f}:d={FADE}[out]")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-filter_complex", fc, "-map", "[out]",
                            "-ac", "1", "-ar", str(sr), "-c:a", "pcm_s16le", str(VO / f"{k}.wav")], check=True)
        print(f"cut {len(present)} files into {VO}")

    # ---- vo_boundaries.md
    def six(ws, tail=False):
        ws = ws[-6:] if tail else ws[:6]
        return " ".join(w["word"] for w in ws)

    lines = [f"# vo_boundaries.md: {src_name} split into scenes", "",
             f"Source: {a.src} ({total:.3f} s, {sr} Hz), read-only. Leading/trailing silence trimmed to {LEAD} s. "
             f"Every cut is in real silence (< {SIL_DB:.0f} dBFS, the first silent run >= 0.12 s between the two "
             f"words); Whisper's word gaps are not trusted on their own. 0.05 s fades. "
             f"Retake removals are listed in the note column (times relative to the scene start in {src_name}).", "",
             "| scene | title | start | end | file duration | first 6 words heard | last 6 words heard | cut level | note |",
             "|---|---|---|---|---|---|---|---|---|"]
    tot = rem_tot = 0.0
    for k in keys:
        if k in absent:
            lines.append(f"| ⚠️ {k} | {scenes[k]['title']} | — | — | — | — | — | | {warn[k]} |")
            continue
        s, e = bounds[k]
        r = sum(y - x for x, y in removed.get(k, []))
        rem_tot += r
        tot += e - s - r
        sw = words_in(s, e, removed.get(k, []))
        lvl = f"{rms_db(audio, sr, s):.0f} dB" if k != "scene_01" else ""
        flag = "⚠️ " if k in warn else ""
        note = "; ".join(x for x in (warn.get(k), notes.get(k), *retake_log.get(k, [])) if x)
        lines.append(f"| {flag}{k} | {scenes[k]['title']} | {s:.2f} | {e:.2f} | {e - s - r:.2f} | "
                     f"{six(sw)} | {six(sw, True)} | {lvl} | {note} |")
    expect = end_all - cut["scene_01"] - rem_tot
    lines += ["", f"Sum of {len(present)} file durations: {tot:.3f} s. {src_name} {total:.3f} s minus trimmed silence "
              f"({cut['scene_01']:.3f} s at the start, {total - end_all:.3f} s at the end) minus removed retakes "
              f"({rem_tot:.3f} s) = {expect:.3f} s. Difference {tot - expect:+.3f} s → "
              f"{'OK' if abs(tot - expect) <= 0.5 else 'FAIL'}."]
    (DATA / "vo_boundaries.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # ---- 1e version check
    vers = sorted(SCRIPTS.glob("90s-supermodels-then-now-script-v*.txt"))
    vres = []
    for vp in vers:
        sc, _ = parse(vp)
        toks = [t for k in sc for t in norm_words(sc[k]["text"])]
        vres.append((vp.name, 100 * len(align(toks, heard)) / max(1, len(toks)), len(toks)))

    def phrase_score(k, phrase):
        if k in absent:
            return 0.0
        p = norm_words(phrase)
        h = norm_words(" ".join(w["word"] for w in words_in(*bounds[k], removed.get(k, []))))
        return max((difflib.SequenceMatcher(None, p, h[i:i + len(p)]).ratio()
                    for i in range(max(1, len(h) - len(p) + 1))), default=0.0)

    rows = []
    for k in keys:
        c = checks[k]
        probs = []
        if k in absent:
            probs.append("NOT RECORDED")
        if c["miss"]:
            probs.append("missing")
        if c["extra"]:
            probs.append("extra")
        if c["retakes"]:
            probs.append("retake NOT cut")
        if c["wpm"] and (c["wpm"] < 120 or c["wpm"] > 210):
            probs.append(f"wpm {c['wpm']:.0f}")
        if k in warn and k not in absent:
            probs.append("boundary ⚠️")
        info = "retake cut" if removed.get(k) else ""
        s, e = bounds.get(k, (0.0, 0.0))
        r = sum(y - x for x, y in removed.get(k, []))
        rows.append({"k": k, "probs": probs, "info": info, "dur": e - s - r, **c})

    out = [f"# vo_check.md: {src_name} scenes vs script v4", "",
           f"Heard words: faster-whisper medium.en over {src_name} ({a.words}); scenes with missing words get a "
           f"second, scene-length Whisper pass before they're reported. Names count as matched at difflib ratio "
           f"≥ 0.5. MISSING = 3+ script words in a row not heard; EXTRA = 4+ heard words not in the script. "
           f"Stats are AFTER retake removal. Times relative to the scene start.", "",
           "| scene | problems | words in script | match % | MISSING | EXTRA | seconds | wpm | silences > 1.5 s | retakes |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    rows.sort(key=lambda r: (not r["probs"], not r["info"], r["k"]))
    for r in rows:
        rt = "<br>".join(retake_log.get(r["k"], []))
        st_ = ", ".join(r["probs"] + ([r["info"]] if r["info"] else [])) or "OK"
        out.append(f"| {r['k']} | {st_} | {r['n']} | {r['pct']:.1f} | "
                   f"{'<br>'.join(chr(34) + m + chr(34) for m in r['miss'])} | {'<br>'.join(r['extra'])} | "
                   f"{r['dur']:.1f} | {r['wpm']:.0f} | {', '.join(r['sil'])} | {rt} |")
    out += ["", "## Lines checked specifically", ""]
    for k, ph in SPECIFIC:
        sc_ = phrase_score(k, ph)
        out.append(f"- {k} \"{ph}\": {100 * sc_:.0f}% → {'HEARD' if sc_ >= 0.8 else 'NOT HEARD'}")
    out += ["", "## Speech in the audio that no transcribed word covers (> 0.8 s)", ""]
    out += [f"- {x:.2f}-{y:.2f} s ({y - x:.2f} s)" for x, y in uncovered] or ["- none"]
    out += ["", "## 1e: which version was read", ""]
    for name, pct, n in vres:
        out.append(f"- {name}: {pct:.1f}% of {n} script words heard")
    if len(vres) == 1:
        out.append("- No older versions (v1-v3) are in scripts/, so only v4 can be compared.")
    out += ["", "v4-only test lines (best fuzzy match in that scene's transcript):"]
    for k, phrase, alt in TEST_LINES:
        sc_ = phrase_score(k, phrase)
        out.append(f"- {k} \"{phrase}\" ({alt}): {100 * sc_:.0f}% → {'HEARD' if sc_ >= 0.8 else 'NOT HEARD'}")
    (DATA / "vo_check.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    json.dump({"source": a.src, "bounds": bounds, "warn": warn, "absent": sorted(absent), "removed": removed,
               "missing": {r["k"]: r["miss"] for r in rows if r["miss"]},
               "problems": {r["k"]: r["probs"] for r in rows if r["probs"]},
               "uncovered": uncovered}, open(DATA / "vo_bounds.json", "w"), indent=1)
    print(f"files {len(present)}; sum {tot:.3f} vs {expect:.3f}; retakes cut in {len(removed)} scenes; "
          f"problem scenes {sum(1 for r in rows if r['probs'])}: "
          f"{', '.join(r['k'] + ' ' + '/'.join(r['probs']) for r in rows if r['probs'])}")


if __name__ == "__main__":
    main()
