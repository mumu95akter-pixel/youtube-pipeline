"""Re-transcribe (scene-length, VAD on) every scene that vo_split reported with missing words, plus the
neighbours of any scene that wasn't found at all, and merge the words into the words JSON. The long-window
pass sometimes drops whole phrases that ARE in the audio. The first pass is backed up as *_pass1.json.

    py -3.14 videos/supermodels-90s/repass.py [--src public/audio/v2.wav] [--words public/data/v2_words.json]
"""
import argparse
import json
import shutil
from pathlib import Path

import librosa
from faster_whisper import WhisperModel

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument("--src", default="public/audio/v2.wav")
ap.add_argument("--words", default="public/data/v2_words.json")
a = ap.parse_args()

B = json.loads((ROOT / "public/data/vo_bounds.json").read_text())
P = ROOT / a.words
D = json.loads(P.read_text(encoding="utf-8"))
bounds = B["bounds"]
keys = sorted(bounds)
todo = set(B.get("missing", {})) - set(B["absent"])
for k in B["absent"]:  # an unfound scene's words may sit inside a neighbour: re-pass both neighbours
    n = int(k[-2:])
    todo |= {f"scene_{n - 1:02d}", f"scene_{n + 1:02d}"} & set(bounds)
spans = sorted(tuple(bounds[k]) for k in todo)
spans += [tuple(u) for u in B.get("uncovered", [])]
if not spans:
    print("nothing to re-pass")
    raise SystemExit(0)
bak = P.with_name(P.stem + "_pass1.json")
if not bak.exists():
    shutil.copy(P, bak)
audio, _ = librosa.load(str(ROOT / a.src), sr=16000, mono=True)
model = WhisperModel("medium.en", device="cpu", compute_type="int8")
words = D["words"]
D.setdefault("repass", [])
for s, e in spans:
    s, e = max(0.0, s - 0.3), e + 0.3
    segs, _ = model.transcribe(audio[int(s * 16000):int(e * 16000)], language="en", vad_filter=True, beam_size=5,
                               word_timestamps=True, condition_on_previous_text=False)
    new = [{"word": w.word.strip(), "start": round(w.start + s, 3), "end": round(w.end + s, 3),
            "p": round(w.probability, 3)} for sg in segs for w in (sg.words or [])]
    old_n = sum(1 for w in words if s <= (w["start"] + w["end"]) / 2 < e)
    if len(new) >= old_n:  # never replace with fewer words
        words = [w for w in words if not (s <= (w["start"] + w["end"]) / 2 < e)] + new
    D["repass"].append({"start": round(s, 3), "end": round(e, 3), "old": old_n, "new": len(new)})
    print(f"re-pass {s:.1f}-{e:.1f}s: {old_n} -> {len(new)} words", flush=True)
D["words"] = sorted(words, key=lambda w: w["start"])
P.write_text(json.dumps(D, ensure_ascii=False, indent=0), encoding="utf-8")
