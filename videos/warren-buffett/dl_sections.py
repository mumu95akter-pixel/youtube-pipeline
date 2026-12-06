"""Long sources: download only the needed sections (<=1080p) -> SCRATCH/yt/<id>_<start>.mp4 (times = source seconds - start).
Then faster-whisper on each section -> out/warren-buffett/clipasr/<id>_<start>.json in SOURCE seconds."""
import json, os, subprocess, sys, librosa, yt_dlp
from yt_dlp.utils import download_range_func
from faster_whisper import WhisperModel
S = open("videos/warren-buffett/.scratch").read().strip(); D = f"{S}/yt"; os.makedirs(D, exist_ok=True)
SEC = json.load(open("videos/warren-buffett/sections.json"))
model = None
for v, rngs in SEC.items():
    for a, b in rngs:
        out = f"{D}/{v}_{a}.mp4"; js = f"out/warren-buffett/clipasr/{v}_{a}.json"
        if not os.path.exists(out):
            o = dict(quiet=True, no_warnings=True, noprogress=True, format="bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/bv*[height<=1080]+ba/b",
                     merge_output_format="mp4", download_ranges=download_range_func(None, [(a, b)]), force_keyframes_at_cuts=True, outtmpl=f"{D}/{v}_{a}.%(ext)s")
            with yt_dlp.YoutubeDL(o) as y: y.download(["https://www.youtube.com/watch?v=" + v])
        if not os.path.exists(js):
            model = model or WhisperModel(os.path.join(os.path.expanduser("~"), ".cache", "faster-whisper", "small.en"), device="cpu", compute_type="int8", cpu_threads=3)
            wav = f"{D}/_w.wav"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", out, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
            z, _ = librosa.load(wav, sr=16000, mono=True)
            segs, _ = model.transcribe(z, word_timestamps=True, vad_filter=True, beam_size=5, language="en")
            json.dump([[x.word.strip(), round(a + x.start, 2), round(a + x.end, 2)] for s in segs for x in (s.words or [])], open(js, "w", encoding="utf-8"), ensure_ascii=False)
        print("OK", v, a, b, flush=True)
