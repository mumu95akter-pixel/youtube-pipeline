import json, glob, os, subprocess, tempfile
import voice_sync
out = {}
for f in sorted(glob.glob("public/clips/scene_*.mp4")):
    wav = os.path.join(tempfile.gettempdir(), "c.wav")
    subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-ac","1","-ar","16000",wav],check=True)
    try: w,_ = voice_sync.transcribe(wav,"small.en")
    except Exception as e: w=[]
    out[os.path.basename(f)] = [[a,b,c] for a,b,c in w]
    print(os.path.basename(f), " ".join(x[0] for x in w)[:110], flush=True)
json.dump(out, open("out/stewart/clip_words.json","w"))
