"""Word timings for the Warren Buffett VO chunks (faster-whisper small.en, word_timestamps=True).
Cached per chunk in out/warren-buffett/asr_N.json as [word, start, end] (chunk-local seconds)."""
import json, os, sys
import librosa
from faster_whisper import WhisperModel, download_model
name = "small.en"
md = os.path.join(os.path.expanduser("~"), ".cache", "faster-whisper", name)
if not os.path.exists(os.path.join(md, "model.bin")): download_model(name, output_dir=md)
model = WhisperModel(md, device="cpu", compute_type="int8")
for n in range(1, 7):
    p = f"out/warren-buffett/asr_{n}.json"
    if os.path.exists(p): continue
    a, _ = librosa.load(f"public/audio/Chunk{n}.wav", sr=16000, mono=True)
    segs, _ = model.transcribe(a, word_timestamps=True, vad_filter=False, beam_size=5, language="en")
    w = [[x.word.strip(), round(x.start, 3), round(x.end, 3)] for s in segs for x in (s.words or [])]
    json.dump(w, open(p, "w")); print(n, len(w), "words", flush=True)
