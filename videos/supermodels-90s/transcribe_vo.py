"""Step 1c: transcribe a voiceover WAV (read-only) -> words JSON. Default: v2.wav -> public/data/v2_words.json.

    py -3.14 videos/supermodels-90s/transcribe_vo.py [--model medium.en] [--window 600]
Windows of `window` s with 5 s overlap; words merged by time (each overlap split at its midpoint).
"""
import argparse
import json
import sys
import time
from pathlib import Path

import librosa
from faster_whisper import WhisperModel

ROOT = Path(__file__).resolve().parents[2]
SR = 16000

ap = argparse.ArgumentParser()
ap.add_argument("--model", default="medium.en")
ap.add_argument("--window", type=float, default=600.0)
ap.add_argument("--overlap", type=float, default=5.0)
ap.add_argument("--src", default="public/audio/v2.wav")
ap.add_argument("--out", default="public/data/v2_words.json")
a = ap.parse_args()
SRC = ROOT / a.src
OUT = ROOT / a.out

audio, _ = librosa.load(str(SRC), sr=SR, mono=True)  # read-only copy in memory
dur = len(audio) / SR
print(f"loaded {dur:.2f}s", flush=True)
try:
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
except Exception as e:  # noqa: BLE001
    print(f"{a.model} failed ({e}); falling back to small.en", flush=True)
    a.model = "small.en"
    model = WhisperModel(a.model, device="cpu", compute_type="int8")

words = []
t0 = time.time()
start = 0.0
while start < dur:
    end = min(dur, start + a.window)
    seg_audio = audio[int(start * SR):int(end * SR)]
    segs, _ = model.transcribe(seg_audio, language="en", word_timestamps=True, vad_filter=True,
                               beam_size=5, condition_on_previous_text=False)
    # keep words whose midpoint falls in this window's "own" zone
    lo = start + (a.overlap / 2 if start > 0 else 0)
    hi = end - (a.overlap / 2 if end < dur else -1)
    n = 0
    for s in segs:
        for w in s.words or []:
            ws, we = w.start + start, w.end + start
            mid = (ws + we) / 2
            if lo <= mid < hi:
                words.append({"word": w.word.strip(), "start": round(ws, 3), "end": round(we, 3),
                              "p": round(w.probability, 3)})
                n += 1
    print(f"window {start:.0f}-{end:.0f}s: {n} words, {time.time() - t0:.0f}s elapsed", flush=True)
    if end >= dur:
        break
    start = end - a.overlap

words.sort(key=lambda w: w["start"])
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps({"model": a.model, "source": a.src, "duration": round(dur, 3),
                           "words": words}, ensure_ascii=False, indent=0), encoding="utf-8")
print(f"wrote {OUT} ({len(words)} words, model {a.model})", flush=True)
sys.exit(0)
