"""Music bed + final audio mix for "50 More Adult Film Stars (Part 2)".

    python tools/as2_music.py            # writes public/audio/as2_mix.wav + public/data/music_plan.json/.md

Tracks (YouTube Audio Library, official uploads, public/audio/):
  01_open_close_Operatic3  scene_01 + close from "Put part one and part two together"
  02_era1_JaneStreet       Era 1 from "Era one."
  03_era2_TropicFuse       Era 2 from "Era two." and (no official Era 3 track) restarted on "Era three." (brief rule)
  05_era4_Venetian         Era 4 from "Era four."
  06_ending_BreakfastAlone scene_50 start .. "Put part one"
  07_sting_HappyHaunts     5 reveal stings (backup for Cats Searching for the Truth)
Levels: VO -16 LUFS (vo_norm), beds -29 LUFS, stings -24 LUFS. Loops only on bar lines, jump back a multiple
of 8 bars, 2 s equal-power crossfade centred in a speech pause. Kevin MacLeod / Allison Mack files never read.
"""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from as2_align import find, load, pauses, sentence_of  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
AUD = ROOT / "public" / "audio"
DATA = ROOT / "public" / "data"
SR = 48000
BED_LUFS, STING_LUFS = -29.0, -24.0
TR = {k: AUD / f for k, f in {
    "op": "01_open_close_Operatic3.mp3", "jane": "02_era1_JaneStreet.mp3", "tropic": "03_era2_TropicFuse.mp3",
    "ven": "05_era4_Venetian.mp3", "bfast": "06_ending_BreakfastAlone.mp3", "sting": "07_sting_HappyHaunts.mp3"}.items()}


def decode(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype="<f4").reshape(-1, 2).copy()


def lufs(x):
    import pyloudnorm as pyln
    return pyln.Meter(SR).integrated_loudness(x.astype(np.float64))


def analyse(x):
    import librosa
    y = librosa.resample(x.mean(axis=1), orig_sr=SR, target_sr=22050)
    _, beats = librosa.beat.beat_track(y=y, sr=22050, units="time")
    rms = librosa.feature.rms(y=y, hop_length=2205)[0]
    db = 20 * np.log10(rms + 1e-9)
    med = np.median(db)
    t = np.arange(len(db)) * 0.1
    sound_from = float(t[np.argmax(db > med - 20)])
    loud_until = float(t[len(db) - 1 - np.argmax(db[::-1] > med - 6)])
    return {"beats": [float(b) for b in beats], "sound_from": sound_from, "loud_until": loud_until,
            "dur": len(x) / SR}


class Track:
    def __init__(self, key):
        self.key, self.path = key, TR[key]
        self.x = decode(self.path)
        a = analyse(self.x)
        self.__dict__.update(a)
        self.lufs = lufs(self.x)
        self.gain = 10 ** ((BED_LUFS - self.lufs) / 20)
        b = self.beats
        self.start_src = b[0] if b[0] - self.sound_from < 1.0 else self.sound_from


def plan_bed(tr, g0, g1, src0, P, log):
    """Segments [(src_from, g_at, g_end)] that cover global g0..g1, looping on bar lines inside pauses."""
    b = np.array(tr.beats)
    segs = []
    src_from, g_at = src0, g0
    usable = tr.loud_until - 1.0
    while True:
        g_track_end = g_at + (usable - src_from)
        if g_track_end >= g1:
            segs.append((src_from, g_at, g1))
            return segs
        # candidate jump beats: bar lines (every 4 beats) in the last 45 s of usable track, after src_from + 8 s
        i_from = int(np.searchsorted(b, src_from))
        cand = [i for i in range(i_from, len(b)) if (i - i_from) % 4 == 0
                and src_from + 8 <= b[i] <= usable - 1.0 and b[i] >= usable - 45]
        best = None
        for i in cand:
            gt = g_at + (b[i] - src_from)
            if gt >= g1 - 3:
                continue
            # distance from the nearest speech pause centre (0 if inside with 0.15 s margin)
            d = min((0 if s + 0.15 <= gt <= e - 0.15 else min(abs(gt - (s + e) / 2), 9)) for s, e in P)
            key = (d, -b[i])
            if best is None or key < best[0]:
                best = (key, i, gt)
        if best is None:  # very short remaining span: just play on
            segs.append((src_from, g_at, g1))
            return segs
        (d, _), i, gt = best
        # jump back a multiple of 32 beats (8 bars) to the earliest target after the first 8 bars of music
        i0 = int(np.searchsorted(b, tr.start_src)) + 32
        j = i
        while j - 32 >= i0:
            j -= 32
        if j == i:
            j = max(i0 % 32, i - 32)
        segs.append((src_from, g_at, gt))
        log.append(f"{tr.key}: loop at {gt:.2f}s (src {b[i]:.2f} -> {b[j]:.2f}), pause distance {d:.2f}s")
        src_from, g_at = float(b[j]), gt


def render_segs(buf, tr, segs, fade_first=0.05, xf=2.0, fade_last=0.0, last_fade_len=1.5):
    for k, (src_from, g_at, g_end) in enumerate(segs):
        first, last = k == 0, k == len(segs) - 1
        pre = fade_first if first else xf / 2
        post = (fade_last if last else xf / 2)
        s_src = src_from - pre
        if s_src < 0:
            pre += s_src
            s_src = 0
        n_pre = int(round(pre * SR))
        n_body = int(round((g_end - g_at) * SR))
        n_post = int(round(post * SR))
        a = int(round(s_src * SR))
        seg = tr.x[a:a + n_pre + n_body + n_post].copy()
        n = len(seg)
        env = np.ones(n, dtype=np.float32)
        if n_pre:
            t = np.linspace(0, np.pi / 2, n_pre, dtype=np.float32)
            env[:n_pre] = np.sin(t)
        if not last and n_post:
            t = np.linspace(0, np.pi / 2, min(n_post, n - n_pre - n_body), dtype=np.float32)
            env[n - len(t):] = np.cos(t)
        if last and fade_last == 0.0 and last_fade_len:
            m = min(int(last_fade_len * SR), n)
            env[n - m:] *= np.linspace(1, 0, m, dtype=np.float32)
        g = int(round((g_at - pre) * SR))
        if g < 0:
            seg, env, g = seg[-g:], env[-g:], 0
        e = min(len(buf), g + len(seg))
        buf[g:e] += seg[:e - g] * env[:e - g, None] * tr.gain



def apply_env(buf, pts, chunk=SR * 10):
    """pts: list of (t, gain) breakpoints, multiplied with the buffer (linear interpolation)."""
    if not pts:
        return
    pts = sorted(pts)
    tx = np.array([p[0] for p in pts])
    gx = np.array([p[1] for p in pts])
    for a in range(0, len(buf), chunk):
        t = (np.arange(a, min(len(buf), a + chunk)) / SR)
        buf[a:a + len(t)] *= np.interp(t, tx, gx).astype(np.float32)[:, None]


def duck(t0, t1, gain, ramp_in, ramp_out):
    return [(t0 - ramp_in, 1.0), (t0, gain), (t1, gain), (t1 + ramp_out, 1.0)]


def main():
    A = load()
    P = pauses(A, 0.4)
    log = []
    total = round((A.total + 6.0) * 30) / 30
    n = int(round(total * SR))
    first_word = A.tokens["01"][0][1]
    t_brand = find(A, "I'm Amuse. This is Senpai", "01")[1]
    t_era = {k: A.tokens[s][0][1] for k, s in (("1", "02"), ("2", "12"), ("3", "26"), ("4", "41"))}
    t_s50 = A.tokens["50"][0][1]
    t_leave = find(A, "So that's where we'll leave her story", "51")[2]
    t_put = find(A, "Put part one and part two together", "52")[1]
    t_last = find(A, "See you in the next one", "52")[2]

    T = {k: Track(k) for k in TR}
    for k, t in T.items():
        log.append(f"{t.path.name}: {t.dur:.1f}s, {t.lufs:.1f} LUFS -> gain {20*np.log10(t.gain):+.1f} dB, "
                   f"{len(t.beats)} beats, first beat {t.beats[0]:.2f}s")

    bed = np.zeros((n, 2), dtype=np.float32)
    beds = []  # (track, g0, g1, src0, fade_last)

    # scene_01: Operatic 3 from the first word (first beat on it), to the Era 1 hit
    beds.append(("op", first_word, t_era["1"], T["op"].beats[0], 1.5))
    beds.append(("jane", t_era["1"], t_era["2"], T["jane"].start_src, 1.5))
    beds.append(("tropic", t_era["2"], t_era["3"], T["tropic"].start_src, 1.5))
    beds.append(("tropic", t_era["3"], t_era["4"], T["tropic"].start_src, 1.5))   # Era 3: previous era's track restarted
    beds.append(("ven", t_era["4"], t_s50, T["ven"].start_src, 1.5))
    beds.append(("bfast", t_s50, t_put, T["bfast"].start_src, 1.5))
    # close: Operatic 3 from its most energetic 8-bar phrase that still fits, faded 6 s after the last word
    op = T["op"]
    need = total - t_put
    b = np.array(op.beats)
    best = None
    for i in range(0, len(b) - 32, 32):
        if b[i] + need > op.loud_until:
            break
        a0, a1 = int(b[i] * SR), int(min(op.dur, b[i] + 16) * SR)
        e = float(np.sqrt((op.x[a0:a1] ** 2).mean()))
        if best is None or e > best[0]:
            best = (e, b[i])
    close_src = best[1] if best else op.start_src
    beds.append(("op", t_put, total, close_src, 0.0))

    plan_beds = []
    for k, g0, g1, src0, _ in beds:
        segs = plan_bed(T[k], g0, g1, src0, P, log)
        plan_beds.append({"track": T[k].path.name, "g0": round(g0, 3), "g1": round(g1, 3),
                          "segments": [[round(a, 3), round(b_, 3), round(c, 3)] for a, b_, c in segs]})
    # render each bed in its own window; it fades out over the 1.5 s ending ON the next hit (the pause before it)
    for i, (k, g0, g1, src0, _) in enumerate(beds):
        segs = [tuple(s) for s in plan_beds[i]["segments"]]
        a = max(0, int((g0 - 2.5) * SR))
        e = min(n, int((g1 + 2.5) * SR))
        tmp = np.zeros((e - a, 2), dtype=np.float32)
        shifted = [(s, g - a / SR, ge - a / SR) for s, g, ge in segs]
        render_segs(tmp, T[k], shifted, fade_first=0.03, last_fade_len=0.0)
        if i < len(beds) - 1:  # fade out over 1.5 s ending at the next hit
            fo0 = int((g1 - 1.5) * SR) - a
            fo1 = int(g1 * SR) - a
            tmp[fo0:fo1] *= np.cos(np.linspace(0, np.pi / 2, fo1 - fo0, dtype=np.float32))[:, None]
            tmp[fo1:] = 0
        bed[a:e] += tmp
        del tmp

    # ---- gain envelope on the bed
    groups = []  # each duck is its own 4-point envelope; overlapping ducks multiply
    groups.append(duck(t_brand - 0.5, t_brand, 0.0, 0.08, 0.05))          # 0.5 s silence before "I'm Amuse."
    groups.append(duck(t_leave, t_leave + 1.0, 0.0, 0.1, 0.3))             # 1 s silence after "...leave her story."
    stings = []
    for sid, phrase in (("03", "announced she wants to be mayor of Rome"),
                        ("26", "with the rapper Coolio as her running mate"),
                        ("36", "reportedly sold at auction for ninety-five thousand dollars"),
                        ("43", "And the cards sold out anyway"),
                        ("48", "She funded her own K-pop group, Honey Popcorn")):
        _, p0, p1 = find(A, phrase, sid)
        se = sentence_of(A, sid, p0)
        setup = se["start"]
        if p0 - setup < 1.0:
            prev = [s for s in A.sentences[sid] if s["end"] <= p0 - 0.05]
            setup = prev[-1]["start"] if prev else max(A.offsets[sid], p0 - 3)
        s_end = p0 + 5.0
        groups.append(duck(setup, s_end, 0.0, 0.6, 1.5))
        stings.append({"scene": sid, "phrase": phrase, "setup": round(setup, 2), "at": round(p0, 2),
                       "end": round(s_end, 2)})
    dips = []
    for sid in ("05", "07", "09", "17", "18", "35", "51"):  # 🔒 entries 4, 6, 8, 16, 17, 34, 50
        s = next(s for s in A.sentences[sid] if re.match(r"(Now|Today|These days|Her second act)", s["text"]))
        groups.append(duck(s["start"], s["start"] + 2.0, 10 ** (-6 / 20), 0.25, 0.25))
        dips.append({"scene": sid, "at": s["start"], "line": s["text"][:60]})
    for g in groups:
        apply_env(bed, [(-1, 1.0)] + g + [(total + 1, 1.0)])
    apply_env(bed, [(0, 1.0), (t_last, 1.0), (total, 0.0)])

    # ---- stings (not ducked): 5 s of Happy Haunts from 3 different bar lines, -24 LUFS
    st = T["sting"]
    sb = np.array(st.beats)
    starts = [float(sb[i]) for i in (16, 48, 80, 112, 144) if i < len(sb)]
    sting_layer_peak = 0
    for k, s in enumerate(stings):
        a = int(starts[k % len(starts)] * SR)
        seg = st.x[a:a + 5 * SR].copy()
        g = 10 ** ((STING_LUFS - lufs(seg)) / 20)
        envl = np.ones(len(seg), dtype=np.float32)
        envl[:int(0.03 * SR)] = np.linspace(0, 1, int(0.03 * SR))
        envl[-int(1.2 * SR):] = np.linspace(1, 0, int(1.2 * SR))
        g0 = int(s["at"] * SR)
        bed[g0:g0 + len(seg)] += seg * envl[:, None] * g
        s["sting_src"] = round(starts[k % len(starts)], 2)
        s["gain_db"] = round(float(20 * np.log10(g)), 1)

    # ---- loudness report of the music layer per span (before VO)
    spans = [("scene_01 Operatic 3", first_word, t_era["1"]), ("Era 1 Jane Street", t_era["1"], t_era["2"]),
             ("Era 2 Tropic Fuse", t_era["2"], t_era["3"]), ("Era 3 Tropic Fuse (restart)", t_era["3"], t_era["4"]),
             ("Era 4 Venetian", t_era["4"], t_s50), ("Breakfast Alone", t_s50, t_put), ("Close Operatic 3", t_put, total)]
    span_l = []
    for name, a0, a1 in spans:
        x = bed[int(a0 * SR):int(a1 * SR)]
        span_l.append((name, a0, a1, float(lufs(x)), float(20 * np.log10(np.abs(x).max() + 1e-9))))

    # ---- VO
    for s in json.loads((DATA / "vo_words.json").read_text(encoding="utf-8"))["scenes"]:
        with wave.open(str(ROOT / "public" / s["file"]), "rb") as w:
            assert w.getframerate() == SR
            v = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768.0
        a = int(round(s["start"] * SR))
        bed[a:a + len(v)] += v[:, None] * np.float32(0.70710678)  # mono -> stereo at -3 dB/channel keeps -16 LUFS
    mix = bed
    peak = float(np.abs(mix).max())
    over = int((np.abs(mix) > 10 ** (-1.5 / 20)).any(axis=1).sum())
    log.append(f"pre-limiter peak {20*np.log10(peak):.2f} dBFS; {over} samples ({over/SR*1000:.0f} ms total) above -1.5 dBFS "
               "-> fast peak limiter (alimiter, -1.6 dB, 3 ms attack, auto-level off); nothing else is scaled")
    out = AUD / "as2_mix.wav"
    raw = ROOT / "out" / "adult-stars-part2" / "as2_mix_prelimit.f32"
    raw.parent.mkdir(parents=True, exist_ok=True)
    mix.astype("<f4").tofile(raw)
    del mix, bed
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(raw),
                    "-af", "alimiter=limit=0.83:attack=3:release=60:level=0", "-c:a", "pcm_s16le", str(out)], check=True)
    raw.unlink()
    mix_l = lufs(decode(out))

    plan = {"total": total, "frames": int(round(total * 30)), "beds": plan_beds, "stings": stings, "dips": dips,
            "brand_drop": [round(t_brand - 0.5, 3), round(t_brand, 3)],
            "silence_after_leave": [round(t_leave, 3), round(t_leave + 1, 3)],
            "fade_out": [round(t_last, 3), total], "log": log,
            "spans": [{"name": a, "start": round(b_, 2), "end": round(c, 2), "lufs": round(d, 1), "peak_db": round(e, 1)}
                      for a, b_, c, d, e in span_l],
            "mix_lufs": round(float(mix_l), 2)}
    (DATA / "music_plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
    L = ["# Music plan (as built)", "", f"Mix: public/audio/as2_mix.wav, {total:.2f}s = {plan['frames']} frames @30, "
         f"integrated {mix_l:.1f} LUFS (VO -16, beds -29, stings -24).", "",
         "## Beds (measured music layer, before VO)", "", "| span | start | end | LUFS | peak dBFS |", "|---|---|---|---|---|"]
    L += [f"| {a} | {b_:.2f} | {c:.2f} | {d:.1f} | {e:.1f} |" for a, b_, c, d, e in span_l]
    L += ["", "## Stings (Happy Haunts, bed ducked to 0 from the setup line, back over 1.5 s)", "",
          "| scene | setup from | sting at | phrase |", "|---|---|---|---|"]
    L += [f"| {s['scene']} | {s['setup']:.2f} | {s['at']:.2f}-{s['end']:.2f} | {s['phrase']} |" for s in stings]
    L += ["", "## Private-card dips (-6 dB, 2 s)", ""] + [f"- scene_{d['scene']} at {d['at']:.2f}s: {d['line']}" for d in dips]
    L += ["", "## Other moments", "", f"- 0.5 s silence before \"I'm Amuse\": {t_brand-0.5:.2f}-{t_brand:.2f}",
          f"- 1 s silence after \"So that's where we'll leave her story.\": {t_leave:.2f}-{t_leave+1:.2f}",
          f"- 6 s fade-out: {t_last:.2f}-{total:.2f}", "- scene_22 -> 23: Era 2 bed runs straight through \"She's next.\"",
          "", "## Log", ""] + [f"- {x}" for x in log]
    (DATA / "music_plan.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
