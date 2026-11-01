"""ASR word timestamps on Kim clip audio -> out/kim/clip_words.json

Run after kim_clips.py. Each clip gets word-level timestamps relative to the
clip file start, so kim_build.py can find the exact bite window.

MP4 clips are transcoded to 16 kHz mono WAV in a temp dir before passing to
voice_sync.transcribe, since soundfile (used by librosa) rejects MP4.
"""
import json, os, glob, subprocess, tempfile
import voice_sync

os.makedirs("out/kim", exist_ok=True)
OUT = "out/kim/clip_words.json"
existing = json.load(open(OUT)) if os.path.exists(OUT) else {}

clips = sorted(glob.glob("public/clips/kim_scene_*.mp4"))
print(f"Found {len(clips)} Kim clips", flush=True)

with tempfile.TemporaryDirectory() as tmpdir:
    for path in clips:
        key = os.path.basename(path)[:-4]   # kim_scene_06_05
        if key in existing:
            print(f"  {key} cached", flush=True)
            continue
        print(f"  transcribing {key}...", flush=True)
        wav = os.path.join(tmpdir, key + ".wav")
        try:
            subprocess.run(
                ["ffmpeg", "-y", "-i", path, "-ar", "16000", "-ac", "1", wav],
                capture_output=True, check=True
            )
            words, _ = voice_sync.transcribe(wav, "small.en")
            existing[key] = words
            print(f"    {len(words)} words", flush=True)
        except Exception as e:
            print(f"    FAILED: {e}", flush=True)

json.dump(existing, open(OUT, "w"), indent=1)
print("Done ->", OUT)
