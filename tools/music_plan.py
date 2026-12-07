"""Music plan for Allison Mack (brief STEP 3 + scripts/music.md).

Reads public/data/vo_words.json (the master clock) and writes
  public/data/music.json      tracks with start/end/offset and gain keyframes [t, dB]
                              (dB relative to the track levelled to -16 LUFS; None = silent)
  public/data/music_plan.md   human-readable plan
  out/allison-mack/preview_mix.wav  (with --preview) VO + music, for listening and loudness checks

Levels: bed -13 dB (about -29 LUFS under the -16 LUFS VO), scene_07 -16 dB (-32 LUFS),
scene_08 Long Note Four -15 dB with no swells, swells -6 dB only in pauses / ACT-card gaps.
Track changes are 2 s crossfades centred in the pause between scenes. 8 s fade at the end.
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.path.join(ROOT, "public", "audio")
DATA = os.path.join(ROOT, "public", "data")
TAIL = 8.0                      # picture + music fade after the last word
BED, LOW07, LOW08, SWELL, NEAR0 = -13.0, -16.0, -15.0, -6.0, -32.0
OFF = None                      # silent
VO_GAIN = 10 ** (-3 / 20)       # Remotion: <Audio volume={0.708}> for the mono VO

V = json.load(open(os.path.join(DATA, "vo_words.json"), encoding="utf-8"))
SC = {s["scene"]: s for s in V["scenes"]}
W = {}
for w in V["words"]:
    W.setdefault(w["scene"], []).append(w)


def n(x):
    return re.sub(r"[^a-z0-9]", "", x.lower())


def at(sc, phrase):
    """(global start of first word, global end of last word) of a unique phrase in a scene."""
    t = [n(w["word"]) for w in W[sc]]
    p = [n(x) for x in phrase.split()]
    hits = [i for i in range(len(t)) if t[i:i + len(p)] == p]
    if len(hits) != 1:
        sys.exit(f"phrase not unique/found in {sc}: {phrase!r} -> {hits}")
    i = hits[0]
    return W[sc][i]["gstart"], W[sc][i + len(p) - 1]["gend"]


def first(sc):
    return W[sc][0]["gstart"]


def last(sc):
    return W[sc][-1]["gend"]


def nxt_word(t):
    return min(w["gstart"] for w in V["words"] if w["gstart"] > t + 0.01)


def mid(a, b):
    return (a + b) / 2


FILES = {
    "Hidden Agenda": "01_open_HiddenAgenda.mp3",
    "Clean Soul": "02_smallville_CleanSoul.mp3",
    "Deliberate Thought": "03_unsettled_DeliberateThought.mp3",
    "Investigations": "04_nxivm_Investigations.mp3",
    "Lightless Dawn": "05_dos_LightlessDawn.mp3",
    "Unanswered Questions": "06_admitted_UnansweredQuestions.mp3",
    "Long Note Four": "07_mark_LongNoteFour.mp3",
    "Heartbreaking": "08_ownwords_Heartbreaking.mp3",
}
BANNED = ("on the flip", "jazz in paris", "blue skies", "silent partner")


def probe(f):
    p = os.path.join(AUD, f)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                             capture_output=True, text=True).stdout)
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])
    return d, lufs


def downbeats(f):
    import librosa
    import numpy as np
    y, sr = librosa.load(os.path.join(AUD, f), sr=22050, mono=True)
    _, b = librosa.beat.beat_track(y=y, sr=sr, units="time")
    return np.array(b[::4])


tracks = []


TRIM = {"Lightless Dawn": 2.0}   # dB: these tracks open quietly, lift the bed into -28..-30 LUFS


def track(title, a, b, keys, note, offset=0.0, fin=1.0, fout=2.0):
    """keys: [[t, dB or None], ...] in global seconds; fade in/out are applied on top."""
    tracks.append(dict(title=title, file=FILES[title], start=round(a, 3), end=round(b, 3), offset=round(offset, 3),
                       fadeIn=fin, fadeOut=fout, trim=TRIM.get(title, 0.0), keys=[[round(t, 3), g] for t, g in sorted(keys, key=lambda k: k[0])],
                       note=note))


def dip(t0, t1, level=OFF, ramp=0.3, back=BED):
    """level from t0 to t1 (ramps of `ramp` s outside the window), back to `back` after."""
    return [[t0 - ramp, back], [t0, level], [t1, level], [t1 + ramp, back]]


def swell_in_pause(t_end_line, level=SWELL, base=BED):
    """swell only inside the pause after a line, back to base 0.3 s before the next word."""
    t_next = nxt_word(t_end_line)
    if t_next - t_end_line < 1.0:
        return []
    return [[t_end_line + 0.05, base], [t_end_line + 0.4, level], [t_next - 0.35, level], [t_next - 0.05, base]]


def xfade_point(sc_a, sc_b):
    """centre of the pause between the last word of sc_a and the first word of sc_b."""
    return mid(last(sc_a), first(sc_b))


def build():
    end_all = last("scene_13") + TAIL
    # --- scene_01: Hidden Agenda; 1 s silence right before "In the language of DOS", quote dry
    q0, _ = at("scene_01", "In the language of")
    _, q1 = at("scene_01", "a slave as well as a master")
    x12 = xfade_point("scene_01", "scene_02")
    track("Hidden Agenda", 0.0, x12 + 1.0,
          [[0, BED], [q0 - 1.3, BED], [q0 - 1.0, OFF], [q1 + 0.2, OFF], [q1 + 1.0, BED]],
          "scene_01 bed; silent 1 s before 'In the language of DOS', quote dry, back after 'master'", fin=1.5)

    # --- scene_02-03: Clean Soul from the ACT 1 card; swell after "Fans loved her."; out on the last line of 03
    _, fans = at("scene_03", "Fans loved her")
    nw0, _ = at("scene_03", "and it would be a newspaper that exposed it")
    card1 = (last("scene_01"), first("scene_02"))
    track("Clean Soul", x12 - 1.0, nw0 + 0.3,
          [[x12 - 1.0, BED], [card1[0] + 0.5, SWELL], [card1[1] - 0.35, SWELL], [card1[1] - 0.05, BED + 3],
           [first("scene_03") - 0.6, BED + 3], [first("scene_03") - 0.1, BED]]   # opening of Clean Soul is soft: +3 dB in scene_02
          + swell_in_pause(fans) + [[nw0 - 0.2, BED], [nw0 + 0.3, OFF]],
          "ACT 1 card swell; swell after 'Fans loved her.'; drops out on 'And it would be a newspaper that exposed it.'",
          fin=2.0, fout=0.5)

    # --- scene_04: Deliberate Thought after the 1 s hold; crossfade to Investigations after "kept climbing"
    hold_end = last("scene_03") + 1.0
    _, climb = at("scene_04", "and kept climbing")
    x45 = xfade_point("scene_04", "scene_05")
    card2 = (last("scene_04"), first("scene_05"))
    track("Deliberate Thought", hold_end, x45 + 1.0, [[hold_end, BED]],
          "scene_04 bed (starts after the 1 s silence that ends scene_03); 2 s crossfade in the ACT 2 gap", fin=1.5)

    # --- scene_04 end + scene_05: Investigations (ACT 2 card swell)
    x56 = xfade_point("scene_05", "scene_06")
    track("Investigations", x45 - 1.0, x56 + 1.0,
          [[x45 - 1.0, BED], [card2[0] + 0.6, SWELL], [card2[1] - 0.35, SWELL], [card2[1] - 0.05, BED]],
          "from the pause after 'And kept climbing.' through scene_05; ACT 2 card swell", fin=2.0)

    # --- scene_06: Lightless Dawn (ACT 3 card); near silence on "One of them was Allison Mack.", hold 1 s
    o0, o1 = at("scene_06", "One of them was")
    o1 = W["scene_06"][[w["gstart"] for w in W["scene_06"]].index(o0) + 5]["gend"]   # "... Alison Mack."
    card3 = (last("scene_05"), first("scene_06"))
    x67 = xfade_point("scene_06", "scene_07")
    track("Lightless Dawn", x56 - 1.0, x67 + 1.0,
          [[x56 - 1.0, BED], [card3[0] + 0.6, SWELL], [card3[1] - 0.35, SWELL], [card3[1] - 0.05, BED]]
          + dip(o0, o1 + 1.0, NEAR0, 0.4),
          "ACT 3 card swell; near silence on 'One of them was Allison Mack.' + 1 s hold", fin=2.0)

    # --- scene_07: Unanswered Questions at -32 LUFS for the whole scene
    x78 = xfade_point("scene_07", "scene_08")
    track("Unanswered Questions", x67 - 1.0, x78 + 1.0, [[x67 - 1.0, LOW07]],
          "whole scene very low (-32 LUFS)", fin=2.0)

    # --- scene_08: Long Note Four only, no swells; 1 s silence after "she wept the whole time."
    _, wept = at("scene_08", "she wept the whole time")
    card4 = (last("scene_08"), first("scene_09"))
    x89 = xfade_point("scene_08", "scene_09")
    track("Long Note Four", x78 - 1.0, x89 + 1.0,
          [[x78 - 1.0, LOW08], [wept + 0.05, LOW08], [wept + 0.3, OFF], [wept + 1.3, OFF], [wept + 1.8, LOW08]],
          "low drone from 47 s (steadiest stretch; the track swells at 7-13 s), no swells; 1 s silence after 'she wept the whole time.'",
          offset=47.0, fin=2.0)

    # --- scene_09: Hidden Agenda callback from the ACT 4 card (NYT headline is the first line)
    x910 = xfade_point("scene_09", "scene_10")
    track("Hidden Agenda", x89 - 1.0, x910 + 1.0,
          [[x89 - 1.0, BED], [card4[0] + 0.6, SWELL], [card4[1] - 0.35, SWELL], [card4[1] - 0.05, BED]],
          "callback to the open; ACT 4 card swell; NYT headline", fin=2.0)

    # --- scene_10: Investigations; 1 s silence before "On October the 27th, 2020", back after "prison."
    s0, _ = at("scene_10", "On October the 27th")
    _, pr = at("scene_10", "120 years in prison")
    x1011 = xfade_point("scene_10", "scene_11")
    a, b = x910 - 1.0, x1011 + 1.0
    keys = [[a, BED], [s0 - 1.3, BED], [s0 - 1.0, OFF], [pr + 0.3, OFF], [pr + 1.2, BED]]
    dur, _ = META["Investigations"]
    if b - a > dur - 1.5:
        # too long for one pass: leave pass 1 on a late downbeat, re-enter pass 2 on an earlier downbeat,
        # 1.2 s crossfade (no freeze, no speed change). Keys are global, so the silences apply to both passes.
        import numpy as np
        db = downbeats(FILES["Investigations"])
        need = (b - a) - (dur - 1.5)
        seam = float(db[np.argmin(abs(db - (dur - 25)))])
        reentry = float(db[np.argmin(abs(db - (seam - need - 1.2)))])
        track("Investigations", a, a + seam + 0.6, keys,
              f"scene_10 pass 1 (track 0-{seam:.1f}s, leaves on a downbeat)", fin=2.0, fout=1.2)
        track("Investigations", a + seam - 0.6, b, keys,
              f"scene_10 pass 2 re-enters at {reentry:.1f}s of the track (downbeat), 1.2 s crossfade",
              offset=reentry - 0.6, fin=1.2)
    else:
        track("Investigations", a, b, keys, "scene_10", fin=2.0)

    # --- scene_11: Deliberate Thought; 1 s silence before "(and) he gave her 36 months", back after "three years"
    g0, _ = at("scene_11", "he gave her 36 months")
    _, ty = at("scene_11", "36 months, three years")
    x1112 = xfade_point("scene_11", "scene_12")
    track("Deliberate Thought", x1011 - 1.0, x1112 + 1.0,
          [[x1011 - 1.0, BED], [g0 - 1.3, BED], [g0 - 1.0, OFF], [ty + 0.2, OFF], [ty + 1.0, BED]],
          "1 s silence before 'he gave her thirty-six months', back after 'three years'", fin=2.0)

    # --- scene_12: Heartbreaking; swell only after "neither one cancels the other out."
    _, nc = at("scene_12", "neither one cancels the other out")
    x1213 = xfade_point("scene_12", "scene_13")
    track("Heartbreaking", x1112 - 1.0, x1213 + 1.0,
          [[x1112 - 1.0, BED], [nc + 0.05, BED], [nc + 0.4, SWELL], [first("scene_13") - 0.35, SWELL],
           [first("scene_13") - 0.05, BED]],
          "only swell: after 'And neither one cancels the other out.'", fin=2.0)

    # --- scene_13: Clean Soul callback; 8 s fade after "See you in the next one."
    track("Clean Soul", x1213 - 1.0, end_all, [[x1213 - 1.0, BED + 3]],
          "callback to the Smallville years; 8 s fade after 'See you in the next one.'", fin=2.0, fout=TAIL)
    return end_all


def env_db(tr, t):
    k = tr["keys"]
    if t <= k[0][0]:
        g = k[0][1]
    elif t >= k[-1][0]:
        g = k[-1][1]
    else:
        for (t0, g0), (t1, g1) in zip(k, k[1:]):
            if t0 <= t <= t1:
                if g0 is None and g1 is None:
                    g = None
                else:
                    a = -60.0 if g0 is None else g0
                    b = -60.0 if g1 is None else g1
                    g = a + (b - a) * ((t - t0) / (t1 - t0) if t1 > t0 else 1)
                break
    return g


def preview(end_all):
    import numpy as np
    sr = 48000
    N = int(end_all * sr) + sr
    global MUSIC
    MUSIC = np.zeros((N, 2), np.float32)
    mix = np.zeros((N, 2), np.float32)
    for s in V["scenes"]:
        p = os.path.join(AUD, "vo48", f"{s['scene']}.wav")
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                                         capture_output=True).stdout, np.float32)
        i = int(s["start"] * sr)
        a = a * VO_GAIN            # mono VO on both channels at -3 dB = -16 LUFS in stereo
        mix[i:i + len(a), 0] += a
        mix[i:i + len(a), 1] += a
    for tr in tracks:
        _, lufs = META[tr["title"]]
        lev = -16.0 - lufs + tr["trim"]
        dur = tr["end"] - tr["start"]
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(tr["offset"]), "-t", f"{dur:.3f}", "-i",
                              os.path.join(AUD, tr["file"]), "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"],
                             capture_output=True).stdout
        a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
        t = tr["start"] + np.arange(len(a)) / sr
        g = np.array([env_db(tr, x) for x in t[::480]], dtype=object)
        g = np.array([0.0 if x is None else 10 ** ((x + lev) / 20) for x in g], np.float32)
        g = np.interp(np.arange(len(a)), np.arange(len(g)) * 480, g).astype(np.float32)
        fi, fo = int(tr["fadeIn"] * sr), int(tr["fadeOut"] * sr)
        if fi:
            g[:fi] *= np.linspace(0, 1, min(fi, len(g)), dtype=np.float32)[:len(g[:fi])]
        if fo:
            g[-fo:] *= np.linspace(1, 0, min(fo, len(g)), dtype=np.float32)
        a *= g[:, None]
        i = int(tr["start"] * sr)
        mix[i:i + len(a)] += a[:N - i]
        MUSIC[i:i + len(a)] += a[:N - i]
        del a, g, t
    out = os.path.join(ROOT, "out", "allison-mack", "preview_mix.wav")
    import wave
    with wave.open(out.replace("preview_mix", "music_stem"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(MUSIC, -1, 1) * 32767).astype("<i2").tobytes())
    del MUSIC
    pk = float(np.abs(mix).max())
    pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2")
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
    print(f"preview -> {out}  ({end_all:.1f} s, sample peak {20 * np.log10(pk + 1e-9):.1f} dBFS)")


if __name__ == "__main__":
    for f in os.listdir(AUD):
        if any(b in f.lower().replace("_", " ") for b in BANNED):
            sys.exit(f"banned track in public/audio: {f}")
    META = {t: probe(f) for t, f in FILES.items()}
    end_all = build()
    for tr in tracks:
        d, _ = META[tr["title"]]
        tr["track_len"] = round(d, 1)
        assert tr["offset"] + tr["end"] - tr["start"] <= d + 0.05, f"{tr['title']} too short for {tr['note']}"
    json.dump({"end": round(end_all, 3), "tail": TAIL, "levels_note": "gain dB = key + trim + (-16 - track_lufs); key None = silent",
               "track_lufs": {k: v[1] for k, v in META.items()}, "tracks": tracks},
              open(os.path.join(DATA, "music.json"), "w", encoding="utf-8"), indent=1)
    L = ["# Music plan (Allison Mack)", "", f"Video ends at {end_all:.2f} s (last word + {TAIL:.0f} s fade). "
         "Bed -13 dB re -16 LUFS ≈ -29 LUFS; scene_07 -32 LUFS; scene_08 -31 LUFS; swells ≈ -22 LUFS in pauses only.", "",
         "| # | track | file | start | end | track offset | track LUFS | note |", "|---|---|---|---|---|---|---|---|"]
    for i, tr in enumerate(tracks, 1):
        L.append(f"| {i} | {tr['title']} | {tr['file']} | {tr['start']:.2f} | {tr['end']:.2f} | {tr['offset']:.1f} | "
                 f"{META[tr['title']][1]:.1f} | {tr['note']} |")
    open(os.path.join(DATA, "music_plan.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    if "--preview" in sys.argv:
        preview(end_all)
