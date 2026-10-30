"""Per-scene word timings (faster-whisper) + librosa speech pauses, cached in out/stewart/."""
import json, os, glob
import librosa, numpy as np
import voice_sync
for f in sorted(glob.glob("public/audio/scene_*.wav")):
    n = os.path.basename(f)[6:8]
    wp, pp = f"out/stewart/words_{n}.json", f"out/stewart/pauses_{n}.json"
    if not os.path.exists(wp):
        w, _ = voice_sync.transcribe(f, "small.en")
        json.dump(w, open(wp, "w"))
    if not os.path.exists(pp):
        y, sr = librosa.load(f, sr=22050, mono=True)
        iv = librosa.effects.split(y, top_db=30, frame_length=1024, hop_length=256)
        pz = [[int(a1/sr*1000), int(b0/sr*1000)] for (a0,a1),(b0,b1) in zip(iv[:-1], iv[1:]) if (b0-a1)/sr*1000 >= 150]
        json.dump({"pauses": pz, "lead_ms": int(iv[0][0]/sr*1000), "tail_ms": int((len(y)-iv[-1][1])/sr*1000)}, open(pp, "w"))
    print(n, "ok", flush=True)
