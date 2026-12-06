"""R5 step 1 (local only): audio-only download of every candidate clip, then faster-whisper small.en over the WHOLE audio.
-> out/warren-buffett/clipasr/<id>.json [[word,start,end],...] in source seconds. Audio files are deleted after ASR."""
import json, os, subprocess, sys, librosa, yt_dlp
from faster_whisper import WhisperModel
S = open("videos/warren-buffett/.scratch").read().strip(); A = f"{S}/aud"; O = "out/warren-buffett/clipasr"
os.makedirs(A, exist_ok=True); os.makedirs(O, exist_ok=True)
meta = json.load(open("out/warren-buffett/clipmeta.json", encoding="utf-8"))
model = WhisperModel(os.path.join(os.path.expanduser("~"), ".cache", "faster-whisper", "small.en"), device="cpu", compute_type="int8", cpu_threads=6)
MAXD = 600   # longer sources: located from auto-captions first (captions.py), then windows only (clipasr_win.py)
for v in sys.argv[1:] or sorted([k for k in meta if (meta[k].get("duration") or 0) <= MAXD], key=lambda k: meta[k].get("duration") or 0):
    p = f"{O}/{v}.json"
    if os.path.exists(p): continue
    try:
        with yt_dlp.YoutubeDL(dict(quiet=True, no_warnings=True, format="ba[ext=m4a]/ba", outtmpl=f"{A}/{v}.%(ext)s")) as y: y.download([meta[v]["url"]])
        src = next(f"{A}/{f}" for f in os.listdir(A) if f.startswith(v + "."))
        wav = f"{A}/{v}.wav"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", wav], check=True)
        z, _ = librosa.load(wav, sr=16000, mono=True)
        segs, _ = model.transcribe(z, word_timestamps=True, vad_filter=True, beam_size=5, language="en")
        out = [[x.word.strip(), round(x.start, 2), round(x.end, 2)] for s in segs for x in (s.words or [])]
        json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False)
        os.remove(src); os.remove(wav); print("OK", v, meta[v]["duration"], "s", len(out), "words", flush=True)
    except Exception as e: print("FAIL", v, str(e)[:200], flush=True)
print("DONE", flush=True)
