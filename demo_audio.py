"""Generate a royalty-free demo music bed (kick, hats, pad) for testing.

Usage:
    python demo_audio.py public/audio/demo.wav [--seconds 30] [--bpm 100]
"""
import argparse
import os

import numpy as np
import soundfile as sf

SR = 44100
# Am - F - C - G, as frequencies of each chord's notes
CHORDS = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63),
          (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]


def envelope(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(t / attack, 1.0) * np.exp(-t / decay)


def kick(n):
    t = np.arange(n) / SR
    freq = 50 + 90 * np.exp(-t * 30)  # pitch drop
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * envelope(n, 0.002, 0.18)


def hat(n, rng):
    return rng.standard_normal(n) * envelope(n, 0.001, 0.025) * 0.25


def render(seconds, bpm):
    rng = np.random.default_rng(7)
    total = int(seconds * SR)
    out = np.zeros(total)
    beat = int(SR * 60 / bpm)

    for i, start in enumerate(range(0, total, beat)):
        n = min(beat, total - start)
        out[start:start + n] += kick(n) * (1.0 if i % 4 == 0 else 0.75)
        off = start + beat // 2
        if off < total:
            m = min(beat // 2, total - off)
            out[off:off + m] += hat(m, rng)

    bar = beat * 4
    t = np.arange(bar) / SR
    for j, start in enumerate(range(0, total, bar)):
        n = min(bar, total - start)
        pad = sum(np.sin(2 * np.pi * f * t[:n]) + 0.3 * np.sin(4 * np.pi * f * t[:n])
                  for f in CHORDS[j % len(CHORDS)])
        fade = np.minimum(np.minimum(t[:n] / 0.3, 1.0), (t[n - 1] - t[:n] + 1e-3) / 0.3)
        out[start:start + n] += pad * np.clip(fade, 0, 1) * 0.08

    fade_out = np.ones(total)
    tail = min(total, SR * 2)
    fade_out[-tail:] = np.linspace(1, 0, tail)
    out *= fade_out
    return (out / np.max(np.abs(out)) * 0.9).astype(np.float32)


def main():
    parser = argparse.ArgumentParser(description="Generate a demo music bed.")
    parser.add_argument("output", help="Output .wav path, e.g. public/audio/demo.wav")
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("--bpm", type=float, default=100)
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    sf.write(args.output, render(args.seconds, args.bpm), SR)
    print(f"Wrote {args.output} ({args.seconds:g}s at {args.bpm:g} BPM)")


if __name__ == "__main__":
    main()
