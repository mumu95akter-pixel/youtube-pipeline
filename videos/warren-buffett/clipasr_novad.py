"""Re-run ASR WITHOUT the VAD filter for clips whose VAD transcript came back (nearly) empty -> clipasr/<id>.novad.json"""
import json, os, subprocess, sys, librosa, yt_dlp
from faster_whisper import WhisperModel
S = open("videos/warren-buffett/.scratch").read().strip(); A = f"{S}/aud2"; os.makedirs(A, exist_ok=True)
meta = json.load(open("out/warren-buffett/clipmeta.json", encoding="utf-8"))
model = WhisperModel(os.path.join(os.path.expanduser("~"), ".cache", "faster-whisper", "small.en"), device="cpu", compute_type="int8", cpu_threads=3)
for v in sys.argv[1:]:
    p = f"out/warren-buffett/clipasr/{v}.novad.json"
    if os.path.exists(p): continue
    with yt_dlp.YoutubeDL(dict(quiet=True, no_warnings=True, format="ba[ext=m4a]/ba", outtmpl=f"{A}/{v}.%(ext)s")) as y: y.download([meta[v]["url"]])
    src = next(f"{A}/{f}" for f in os.listdir(A) if f.startswith(v + ".") and not f.endswith(".wav")); wav = f"{A}/{v}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", wav], check=True)
    z, _ = librosa.load(wav, sr=16000, mono=True)
    segs, _ = model.transcribe(z, word_timestamps=True, vad_filter=False, beam_size=5, language="en", condition_on_previous_text=False)
    out = [[x.word.strip(), round(x.start, 2), round(x.end, 2)] for s in segs for x in (s.words or [])]
    json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False); os.remove(src); os.remove(wav); print(v, len(out), flush=True)
