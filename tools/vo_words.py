"""Word timings for the Allison Mack VO (faster-whisper small.en, word_timestamps=True).

Reads public/audio/vo48/scene_NN.wav (normalized). Caches per scene in
public/data/asr/scene_NN.json; writes public/data/vo_words.json with
scene, word, start, end (scene-local), gstart, gend (global) and frame (gstart*30).

Timeline: scenes back to back with GAP s between them; the gap before an ACT
scene is ACT_GAP s so the 1.5-2 s chapter card fits.

    python tools/vo_words.py            # all normalized scenes present
    python tools/vo_words.py --force 03 # redo the ASR for one scene
"""
import argparse
import glob
import json
import os
import subprocess

import librosa
from faster_whisper import WhisperModel, download_model

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "public", "audio", "vo48")
CACHE = os.path.join(ROOT, "public", "data", "asr")
OUT = os.path.join(ROOT, "public", "data", "vo_words.json")
FPS = 30
GAP = 0.6
ACT_GAP = 2.0
ACT_SCENES = {"02", "05", "06", "09"}
BEAT_GAPS = {"13": 2.5}   # user 2026-12-07: 2.5 s before scene_13 so the scene_12 swell has room


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                 "csv=p=0", p], capture_output=True, text=True).stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", default="")
    a = ap.parse_args()
    force = {s.zfill(2) for s in a.force.split(",") if s}
    os.makedirs(CACHE, exist_ok=True)
    files = sorted(glob.glob(os.path.join(SRC, "scene_*.wav")))
    model = None
    scenes, words, t = [], [], 0.0
    for i, f in enumerate(files):
        n = os.path.basename(f)[6:8]
        if i:
            t += BEAT_GAPS.get(n, ACT_GAP if n in ACT_SCENES else GAP)
        cp = os.path.join(CACHE, f"scene_{n}.json")
        if n in force or not os.path.exists(cp):
            if model is None:
                md = os.path.join(os.path.expanduser("~"), ".cache", "faster-whisper", "small.en")
                if not os.path.exists(os.path.join(md, "model.bin")):
                    download_model("small.en", output_dir=md)
                model = WhisperModel(md, device="cpu", compute_type="int8")
            audio, _ = librosa.load(f, sr=16000, mono=True)
            segs, _ = model.transcribe(audio, word_timestamps=True, vad_filter=False, beam_size=5,
                                       language="en")
            w = [[x.word.strip(), round(x.start, 3), round(x.end, 3)] for s in segs for x in (s.words or [])]
            json.dump(w, open(cp, "w", encoding="utf-8"))
            print(f"scene_{n}: {len(w)} words: {' '.join(x[0] for x in w[:10])} ...", flush=True)
        w = json.load(open(cp, encoding="utf-8"))
        d = dur(f)
        scenes.append({"scene": f"scene_{n}", "start": round(t, 3), "duration": round(d, 3),
                       "start_frame": round(t * FPS), "act_card_before": n in ACT_SCENES})
        for word, s, e in w:
            words.append({"scene": f"scene_{n}", "word": word, "start": s, "end": e,
                          "gstart": round(t + s, 3), "gend": round(t + e, 3), "frame": round((t + s) * FPS)})
        t += d
    json.dump({"fps": FPS, "gap": GAP, "act_gap": ACT_GAP, "beat_gaps": BEAT_GAPS, "total_seconds": round(t, 3),
               "total_frames": round(t * FPS), "scenes": scenes, "words": words},
              open(OUT, "w", encoding="utf-8"), indent=1)
    print(f"{len(scenes)} scenes, {len(words)} words, {t:.1f} s -> {OUT}")


if __name__ == "__main__":
    main()
