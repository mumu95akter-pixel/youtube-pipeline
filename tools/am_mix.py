"""One audio stem for Allison Mack: VO + music + SFX -> public/audio/stems/am_mix.wav (48 kHz stereo, 16-bit).
Same gain math as tools/music_plan.py --preview (the mix measured in loudness_table.md): VO scene WAVs at -3 dB on both
channels at the scene starts of vo_words.json, music tracks from music.json (both copied into renders/allison-mack.json) (gain dB = key + trim + (-16 - track LUFS),
key None = silent, linear ramps between keys, fades), SFX from renders/allison-mack.json. No limiter here: the final
encode applies alimiter once (R5). Runs locally and on the Actions runner (needs numpy + ffmpeg).
Usage: python tools/am_mix.py
"""
import json
import os
import subprocess
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.path.join(ROOT, "public", "audio")
SR = 48000
P = json.load(open(os.path.join(ROOT, "renders", "allison-mack.json"), encoding="utf-8"))
M = P["mix"]["music"]   # copy of public/data/music.json (tools/am_props.py), so the runner reads only the props file
VO_GAIN = 10 ** (-3 / 20)


def dec(path, ch, ss=None, t=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.4f}"] if ss else []) + (["-t", f"{t:.4f}"] if t else [])
    raw = subprocess.run(cmd + ["-i", path, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    return a.reshape(-1, ch).copy() if ch > 1 else a.copy()


def env_db(keys, t):
    """dB per sample time t (array) from keys [[t, dB|None]]; None = -60 dB at the ramp ends, silent when both ends are None."""
    kt = np.array([k[0] for k in keys])
    kv = np.array([-60.0 if k[1] is None else k[1] for k in keys])
    g = np.interp(t, kt, kv)
    off = np.zeros(len(t), bool)
    for (t0, g0), (t1, g1) in zip(keys, keys[1:]):
        if g0 is None and g1 is None:
            off |= (t >= t0) & (t <= t1)
    if keys[-1][1] is None:
        off |= t >= keys[-1][0]
    if keys[0][1] is None:
        off |= t <= keys[0][0]
    return g, off


def main():
    N = int(P["totalF"] / P["fps"] * SR)
    mix = np.zeros((N, 2), np.float32)
    for s in P["mix"]["vo"]:
        a = dec(os.path.join(ROOT, "public", s["file"]), 1) * VO_GAIN
        i = int(round(s["start"] * SR)); a = a[:N - i]
        mix[i:i + len(a)] += a[:, None]
    for tr in M["tracks"]:
        lev = -16.0 - M["track_lufs"][tr["title"]] + tr["trim"]
        a = dec(os.path.join(AUD, tr["file"]), 2, tr["offset"], tr["end"] - tr["start"])
        t = tr["start"] + np.arange(len(a)) / SR
        g, off = env_db(tr["keys"], t)
        g = (10 ** ((g + lev) / 20)).astype(np.float32); g[off] = 0
        fi, fo = int(tr["fadeIn"] * SR), int(tr["fadeOut"] * SR)
        if fi: g[:fi] *= np.linspace(0, 1, len(g[:fi]), dtype=np.float32)
        if fo: g[-fo:] *= np.linspace(1, 0, len(g[-fo:]), dtype=np.float32)
        i = int(round(tr["start"] * SR)); a = (a * g[:, None])[:N - i]
        mix[i:i + len(a)] += a
        del a, g, t, off
    for x in P["sfx"]:
        a = dec(os.path.join(ROOT, "public", x["file"]), 2, None, x["durF"] / P["fps"]) * x["vol"]
        fd = min(len(a), int(0.02 * SR)); a[-fd:] *= np.linspace(1, 0, fd, dtype=np.float32)[:, None]
        i = int(round(x["startF"] / P["fps"] * SR)); a = a[:N - i]
        mix[i:i + len(a)] += a
    pk = float(np.abs(mix).max())
    os.makedirs(os.path.join(AUD, "stems"), exist_ok=True)
    out = os.path.join(AUD, "stems", "am_mix.wav")
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
    print(f"mix -> {out}: {N / SR:.2f} s, sample peak {20 * np.log10(pk + 1e-9):.1f} dBFS, {len(P['sfx'])} sfx")


if __name__ == "__main__":
    main()
