"""Per-scene word timings for the adult-actresses VO (faster-whisper small.en, word_timestamps=True).
Cached per scene in out/adult-actresses-then-vs-now/asr_XX.json as [word, start, end] (scene-local seconds)."""
import json, os, glob, sys
import librosa
from faster_whisper import WhisperModel, download_model
name = "small.en"
md = os.path.join(os.path.expanduser("~"), ".cache", "faster-whisper", name)
if not os.path.exists(os.path.join(md, "model.bin")): download_model(name, output_dir=md)
model = WhisperModel(md, device="cpu", compute_type="int8")
files = sys.argv[1:] or sorted(glob.glob("public/audio/scene_*.wav"))
for f in files:
    n = os.path.basename(f)[6:8]; p = f"out/adult-actresses-then-vs-now/asr_{n}.json"
    if os.path.exists(p): continue
    a, _ = librosa.load(f, sr=16000, mono=True)
    segs, _ = model.transcribe(a, word_timestamps=True, vad_filter=False, beam_size=5, language="en")
    w = [[x.word.strip(), round(x.start, 3), round(x.end, 3)] for s in segs for x in (s.words or [])]
    json.dump(w, open(p, "w")); print(n, len(w), "words", " ".join(x[0] for x in w[:12]), flush=True)
