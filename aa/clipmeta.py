"""yt-dlp metadata only (no download): title, channel, duration, availability -> out/.../clipmeta.json"""
import json, os, sys, yt_dlp
sys.path.insert(0, "aa"); from cliplist import C
P = "out/adult-actresses-then-vs-now/clipmeta.json"; M = json.load(open(P)) if os.path.exists(P) else {}
for sc, ids in C.items():
    for v in ids:
        if v in M: continue
        try:
            with yt_dlp.YoutubeDL(dict(quiet=True, no_warnings=True, skip_download=True)) as y: i = y.extract_info("https://www.youtube.com/watch?v=" + v, download=False)
            M[v] = dict(scene=sc, title=i.get("title"), channel=i.get("channel") or i.get("uploader"), dur=i.get("duration"), w=i.get("width"), h=i.get("height"),
                        date=i.get("upload_date"), age=i.get("age_limit"), url="https://www.youtube.com/watch?v=" + v)
        except Exception as e: M[v] = dict(scene=sc, error=str(e)[:160])
        print(sc, v, M[v].get("dur"), M[v].get("channel"), (M[v].get("title") or M[v].get("error"))[:70], flush=True)
        json.dump(M, open(P, "w"), indent=1)
