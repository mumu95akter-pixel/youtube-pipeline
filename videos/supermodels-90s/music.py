"""Music bed + final audio mix for "50 Forgotten 90s Supermodels" (scripts/music.md, v4 cues).

    py -3.14 videos/supermodels-90s/music.py   -> public/audio/sm90_mix.wav + public/data/music_plan.json/.md

Tracks (Kevin MacLeod, incompetech.com, CC BY 4.0, public/audio/):
  Funkorama            scene_01 cold open (0.5 s silence before "I'm Amuse")
  Bossa Antigua        Era 1  from "Era one."            (scene_02-13)
  Cool Vibes           Era 2  from "Era two."            (scene_14-25)
  Wallpaper            Era 3  from "Era three."          (scene_26-40)
  Local Forecast       Era 4  on the ERA 4 text card (2.0 s gap before scene_41; the era line was not recorded)
  Gymnopedie No 1      soft spans: scene_17 last paragraph, scene_21 "very hard time" .. "almost nothing", scene_42 crash lines
  Clean Soul           scene_52 close, 8 s fade after the last word
Levels: VO -16 LUFS (vo_norm), beds -29 LUFS (about 15 % under the narration). Era cards: 1 s swell (+8 dB), duck under the
first word. Loops only on bar lines (8-bar jumps), crossfades 2 s inside speech pauses. Clip audio is never used.
"""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tools"))
from sm_align import load                                     # noqa: E402
from vo_split import norm_words                               # noqa: E402
import as2_music as M                                         # noqa: E402  (decode/lufs/analyse/plan_bed/render_segs/apply_env/duck)
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")

AUD = ROOT / "public" / "audio"; DATA = ROOT / "public" / "data"; SR = M.SR
M.TR.clear(); M.TR.update({k: AUD / f for k, f in {
    "funk": "01_opening_Funkorama.mp3", "bossa": "02_era1_BossaAntigua.mp3", "cool": "03_era2_CoolVibes.mp3",
    "gym": "04_soft_GymnopedieNo1.mp3", "wall": "05_era3_Wallpaper.mp3", "fore": "06_era4_LocalForecastElevator.mp3",
    "soul": "07_close_CleanSoul.mp3"}.items()})
NAMES = {"funk": "Funkorama", "bossa": "Bossa Antigua", "cool": "Cool Vibes", "gym": "Gymnopedie No 1", "wall": "Wallpaper",
         "fore": "Local Forecast - Elevator", "soul": "Clean Soul"}


def find(A, phrase, sid):
    q = norm_words(phrase); t = [x[0] for x in A.tokens[sid]]
    for i in range(len(t) - len(q) + 1):
        if t[i:i + len(q)] == q: return A.tokens[sid][i][1], A.tokens[sid][i + len(q) - 1][2]
    raise KeyError(f"{sid}: {phrase}")


def sent(A, sid, start_words):
    q = norm_words(start_words)
    for s in A.sentences[sid]:
        if norm_words(s["text"])[:len(q)] == q: return s
    raise KeyError(f"{sid}: {start_words}")


def pauses(A, min_len=0.4):
    allt = [x for sid in sorted(A.tokens) for x in A.tokens[sid]]
    return [(e, s2) for (_, _, e), (_, s2, _) in zip(allt, allt[1:]) if s2 - e >= min_len]


def main():
    A = load(); P = pauses(A); log = []
    last = A.tokens["52"][-1][2]
    total = round((last + 8.5) * 30) / 30; n = int(round(total * SR))
    first = A.tokens["01"][0][1]
    t_brand = find(A, "I'm Amuse. This is Senpai", "01")[0]
    era = {1: A.tokens["02"][0][1], 2: A.tokens["14"][0][1], 3: A.tokens["26"][0][1]}
    era[4] = A.offsets["41"] - 2.0 + 0.15            # ERA 4 card in the 2.0 s pre-gap (no spoken era line)
    t_close = A.tokens["52"][0][1]
    T = {k: M.Track(k) for k in M.TR}
    for k, t in T.items():
        log.append(f"{t.path.name}: {t.dur:.1f}s, {t.lufs:.1f} LUFS -> gain {20*np.log10(t.gain):+.1f} dB, {len(t.beats)} beats")

    # soft spans (Gymnopedie): (g0, g1) -> main bed ducked to 0 with 2 s crossfades centred on the boundaries
    s17 = sent(A, "17", "Her family went through"); soft = [("17", s17["start"] - 0.25, A.tokens["17"][-1][2] + 0.25)]
    s21a = sent(A, "21", "Then, in the early two thousands"); s21b = sent(A, "21", "Then, in September")
    soft.append(("21", s21a["start"] - 0.25, s21b["start"] - 0.1))
    s42a = sent(A, "42", "Then, in two thousand one"); s42b = sent(A, "42", "She came back")
    soft.append(("42", s42a["start"] - 0.25, s42b["start"] - 0.1))

    beds = [("funk", first - 0.25, era[1] - 1.0, T["funk"].beats[0]),
            ("bossa", era[1] - 1.0, era[2] - 1.0, T["bossa"].start_src),
            ("cool", era[2] - 1.0, era[3] - 1.0, T["cool"].start_src),
            ("wall", era[3] - 1.0, era[4], T["wall"].start_src),
            ("fore", era[4], t_close - 0.25, T["fore"].start_src),
            ("soul", t_close - 0.25, total, T["soul"].start_src)]
    bed = np.zeros((n, 2), dtype=np.float32); plan_beds = []
    for i, (k, g0, g1, src0) in enumerate(beds):
        segs = M.plan_bed(T[k], g0, g1, src0, P, log)
        plan_beds.append({"track": T[k].path.name, "g0": round(g0, 3), "g1": round(g1, 3), "segments": [[round(x, 3) for x in s] for s in segs]})
        a = max(0, int((g0 - 2.5) * SR)); e = min(n, int((g1 + 2.5) * SR)); tmp = np.zeros((e - a, 2), dtype=np.float32)
        M.render_segs(tmp, T[k], [(s, g - a / SR, ge - a / SR) for s, g, ge in segs], fade_first=0.03, last_fade_len=0.0)
        if i < len(beds) - 1:                          # 1.5 s fade ending on the next hit
            fo0, fo1 = int((g1 - 1.5) * SR) - a, int(g1 * SR) - a
            tmp[fo0:fo1] *= np.cos(np.linspace(0, np.pi / 2, fo1 - fo0, dtype=np.float32))[:, None]; tmp[fo1:] = 0
        bed[a:e] += tmp; del tmp

    groups = []
    for sid, g0, g1 in soft:                            # main bed out under the soft spans
        groups.append([(g0 - 1.0, 1.0), (g0 + 1.0, 0.0), (g1 - 1.0, 0.0), (g1 + 1.0, 1.0)])
    gym = np.zeros((n, 2), dtype=np.float32); gsrc = T["gym"].start_src
    for sid, g0, g1 in soft:
        segs = M.plan_bed(T["gym"], g0 - 1.0, g1 + 1.0, gsrc, P, log)
        a = max(0, int((g0 - 3.5) * SR)); e = min(n, int((g1 + 3.5) * SR)); tmp = np.zeros((e - a, 2), dtype=np.float32)
        M.render_segs(tmp, T["gym"], [(s, g - a / SR, ge - a / SR) for s, g, ge in segs], fade_first=1.0, last_fade_len=0.0)
        fo0, fo1 = int((g1 - 1.0) * SR) - a, int((g1 + 1.0) * SR) - a
        tmp[fo0:fo1] *= np.cos(np.linspace(0, np.pi / 2, fo1 - fo0, dtype=np.float32))[:, None]; tmp[fo1:] = 0
        gym[a:e] += tmp; del tmp
        plan_beds.append({"track": T["gym"].path.name, "g0": round(g0, 3), "g1": round(g1, 3), "scene": sid})

    sw = 10 ** (8 / 20)                                 # era-card swell +8 dB (~15 % -> ~38 %), 1 s, duck under the first word
    swells = []
    for e_, sid in ((1, "02"), (2, "14"), (3, "26")):
        w0 = A.tokens[sid][0][1]; groups.append([(w0 - 1.3, 1.0), (w0 - 1.0, sw), (w0 - 0.05, sw), (w0 + 0.35, 1.0)]); swells.append((sid, w0 - 1.0, w0))
    w41 = A.tokens["41"][0][1]
    groups.append([(era[4] - 0.3, 1.0), (era[4], sw), (w41 - 0.1, sw), (w41 + 0.35, 1.0)]); swells.append(("41 card", era[4], w41))
    groups.append(M.duck(t_brand - 0.5, t_brand, 0.0, 0.08, 0.05))                       # 0.5 s silence before "I'm Amuse"
    q0, q1 = find(A, "That is a resounding no", "02")                                     # scene_02 quote: ~5 %
    groups.append(M.duck(q0 - 0.3, A.tokens["03"][0][1] - 0.1, 10 ** (-10 / 20), 0.3, 0.3))
    tw = find(A, "And then, in March twenty twenty-six, the twist", "03")[1]                # scene_03: 1 s silence after "the twist."
    groups.append(M.duck(tw + 0.02, tw + 1.02, 0.0, 0.08, 0.4))
    np0 = sent(A, "03", "It's early in the case")                                         # low + neutral under "nothing has been proven"
    groups.append(M.duck(np0["start"], np0["end"], 10 ** (-4 / 20), 0.4, 0.6))
    hb0 = sent(A, "21", "Then, in September")["start"]; hb1 = find(A, "thirty-one years", "21")[1]   # scene_21 swell held
    groups.append([(hb0 - 0.1, 1.0), (hb0 + 0.6, 10 ** (3 / 20)), (hb1 + 0.2, 10 ** (3 / 20)), (hb1 + 1.2, 1.0)])
    r0, r1 = find(A, "with a damaged rudder and a broken daggerboard", "51")              # scene_51: ~8 % under the rudder line
    groups.append(M.duck(r0 - 0.2, r1 + 0.1, 10 ** (-5.5 / 20), 0.3, 0.4))
    ff = find(A, "to the front of the fleet", "51")[1]                                    # build, swell lands after "front of the fleet"
    groups.append([(r1 + 0.5, 1.0), (ff, 10 ** (2 / 20)), (ff + 0.6, 10 ** (7 / 20)), (t_close - 0.6, 10 ** (7 / 20)), (t_close + 0.2, 1.0)])
    for g in groups: M.apply_env(bed, [(-1, 1.0)] + sorted(g) + [(total + 1, 1.0)])
    bed += gym; del gym
    M.apply_env(bed, [(0, 1.0), (last, 1.0), (total, 0.0)])                               # 8 s fade after the last word

    spans = [("scene_01 Funkorama", first, era[1]), ("Era 1 Bossa Antigua", era[1], era[2]), ("Era 2 Cool Vibes", era[2], era[3]),
             ("Era 3 Wallpaper", era[3], era[4]), ("Era 4 Local Forecast", era[4], t_close), ("Close Clean Soul", t_close, total)]
    span_l = [(nm, a0, a1, float(M.lufs(bed[int(a0 * SR):int(a1 * SR)])), float(20 * np.log10(np.abs(bed[int(a0 * SR):int(a1 * SR)]).max() + 1e-9)))
              for nm, a0, a1 in spans]

    vw = json.loads((DATA / "vo_words.json").read_text(encoding="utf-8"))
    for s in vw["scenes"]:
        with wave.open(str(ROOT / "public" / "audio" / "vo_norm" / f"{s['scene']}.wav"), "rb") as w:
            assert w.getframerate() == SR; ch = w.getnchannels()
            v = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768.0
        a = int(round(s["start"] * SR))
        if ch == 1: bed[a:a + len(v)] += v[:, None] * np.float32(0.70710678)
        else: v = v.reshape(-1, ch)[:, :2]; bed[a:a + len(v)] += v
    peak = float(np.abs(bed).max()); over = int((np.abs(bed) > 10 ** (-1.5 / 20)).any(axis=1).sum())
    log.append(f"pre-limiter peak {20*np.log10(peak):.2f} dBFS; {over} samples above -1.5 dBFS -> alimiter -1.6 dB (3 ms attack)")
    out = AUD / "sm90_mix.wav"; raw = ROOT / "out" / "supermodels-90s" / "sm90_mix_prelimit.f32"; raw.parent.mkdir(parents=True, exist_ok=True)
    bed.astype("<f4").tofile(raw); del bed
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(raw),
                    "-af", "alimiter=limit=0.83:attack=3:release=60:level=0", "-c:a", "pcm_s16le", str(out)], check=True); raw.unlink()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c:a", "aac", "-b:a", "256k", str(AUD / "sm90_mix.m4a")], check=True)
    mix_l = M.lufs(M.decode(out))
    plan = {"total": total, "frames": int(round(total * 30)), "beds": plan_beds, "soft": [[s, round(a, 2), round(b, 2)] for s, a, b in soft],
            "swells": [[s, round(a, 2), round(b, 2)] for s, a, b in swells], "era4_card": round(era[4], 3), "fade_out": [round(last, 3), total],
            "log": log, "mix_lufs": round(float(mix_l), 2),
            "spans": [{"name": a, "start": round(b, 2), "end": round(c, 2), "lufs": round(d, 1), "peak_db": round(e, 1)} for a, b, c, d, e in span_l]}
    (DATA / "music_plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
    L = ["# Music plan (as built)", "", f"Mix: public/audio/sm90_mix.wav, {total:.2f}s = {plan['frames']} frames @30, integrated {mix_l:.1f} LUFS "
         "(VO -16, beds -29).", "", "## Beds (music layer before VO)", "", "| span | start | end | LUFS | peak dBFS |", "|---|---|---|---|---|"]
    L += [f"| {a} | {b:.2f} | {c:.2f} | {d:.1f} | {e:.1f} |" for a, b, c, d, e in span_l]
    L += ["", "## Gymnopedie No 1 (soft spans; main bed out, 2 s crossfades)", ""] + [f"- scene_{s}: {a:.2f}-{b:.2f}" for s, a, b in soft]
    L += ["", "## Cues", "", *[f"- era swell +8 dB at {s}: {a:.2f}-{b:.2f}" for s, a, b in swells],
          f"- 0.5 s silence before \"I'm Amuse\": {t_brand-0.5:.2f}", f"- scene_02 quote dip -10 dB: {q0-0.3:.2f} .. scene_03",
          f"- scene_03 1 s silence after \"the twist\": {tw:.2f}", f"- scene_03 -4 dB under \"It's early in the case...\": {np0['start']:.2f}",
          f"- scene_21 +3 dB swell \"she came back\" .. \"thirty-one years\": {hb0:.2f}-{hb1:.2f}",
          f"- scene_51 -5.5 dB under the rudder line {r0:.2f}-{r1:.2f}; +7 dB swell after \"front of the fleet\" {ff:.2f}",
          f"- 8 s fade-out: {last:.2f}-{total:.2f}", "", "## Log", ""] + [f"- {x}" for x in log]
    (DATA / "music_plan.md").write_text("\n".join(L) + "\n", encoding="utf-8"); print("\n".join(L))


if __name__ == "__main__":
    main()
