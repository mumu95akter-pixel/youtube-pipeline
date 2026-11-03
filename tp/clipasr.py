import json, os, sys, glob, librosa
from faster_whisper import WhisperModel
S = open("tp/.scratch").read().strip()
md = os.path.join(os.path.expanduser("~"), ".cache", "faster-whisper", "small.en")
m = WhisperModel(md, device="cpu", compute_type="int8")
P = "out/trump-plaza/clip_asr.json"; out = json.load(open(P)) if os.path.exists(P) else {}
for f in sorted(glob.glob(f"{S}/yt/*.mp4")):
    k = os.path.basename(f)[:-4]
    if k in out: continue
    import subprocess; w = f[:-4] + ".wav"; subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-ac","1","-ar","16000",w])
    try: a, _ = librosa.load(w, sr=16000, mono=True)
    except Exception as e: print(k, "load fail", e); continue
    segs, _ = m.transcribe(a, word_timestamps=False, vad_filter=True, language="en")
    out[k] = [[round(s.start,1), round(s.end,1), s.text.strip()] for s in segs]
    json.dump(out, open(P, "w"), indent=0)
    print("==", k, flush=True)
    for s in out[k][:40]: print(f"  {s[0]:6.1f}-{s[1]:6.1f} {s[2][:120]}", flush=True)
