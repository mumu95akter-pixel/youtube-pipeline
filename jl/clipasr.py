import json, os, sys, glob, librosa
from faster_whisper import WhisperModel
S = open("jl/.scratch").read().strip()
md = os.path.join(os.path.expanduser("~"), ".cache", "faster-whisper", "small.en")
m = WhisperModel(md, device="cpu", compute_type="int8")
P = "out/jennifer-lawrence/clip_asr.json"; out = json.load(open(P)) if os.path.exists(P) else {}
for f in (sys.argv[1:] or sorted(x for x in glob.glob(f"{S}/yt/*.mp4") if len(os.path.basename(x)) == 15)):
    k = os.path.basename(f)[:-4]
    if k in out: continue
    import subprocess; w = f[:-4] + ".wav"; subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-ac","1","-ar","16000",w])
    try: a, _ = librosa.load(w, sr=16000, mono=True)
    except Exception as e: print(k, "load fail", e); continue
    segs, _ = m.transcribe(a, word_timestamps=True, vad_filter=True, language="en")
    out[k] = [[round(s.start,2), round(s.end,2), s.text.strip(), [[x.word.strip(), round(x.start,2), round(x.end,2)] for x in (s.words or [])]] for s in segs]
    json.dump(out, open(P, "w"), indent=0)
    print("==", k, flush=True)
    for s in out[k]: print(f"  {s[0]:6.1f}-{s[1]:6.1f} {s[2][:140]}", flush=True)
