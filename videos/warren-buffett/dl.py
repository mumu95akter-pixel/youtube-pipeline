"""Local only. Video (<=1080p mp4) of each SHORT candidate clip into SCRATCH/yt/<id>.mp4, one at a time.
Long sources (CBC 45 min, 2006 archive, Senate 2 h, BioVault, faceless channels) are fetched later as sections only (dl_sections.py).
Dropped after R5 (not downloaded): Zidlfeyq3qg (C2), dB6PzaB9HLY (host, not Buffett), zPPh6WeW034 (words differ from the narration)."""
import json, os, sys, yt_dlp
S = open("videos/warren-buffett/.scratch").read().strip(); D = f"{S}/yt"; os.makedirs(D, exist_ok=True)
meta = json.load(open("out/warren-buffett/clipmeta.json", encoding="utf-8"))
DROP = {"Zidlfeyq3qg", "dB6PzaB9HLY", "zPPh6WeW034"}
ids = sys.argv[1:] or [v for v, m in meta.items() if v not in DROP and (m.get("duration") or 0) <= 600]
for v in ids:
    out = f"{D}/{v}.mp4"
    if os.path.exists(out): continue
    o = dict(quiet=True, no_warnings=True, noprogress=True, format="bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/bv*[height<=1080]+ba/b",
             merge_output_format="mp4", outtmpl=f"{D}/{v}.%(ext)s")
    try:
        with yt_dlp.YoutubeDL(o) as y: y.download([meta[v]["url"]])
        print("OK", v, flush=True)
    except Exception as e: print("FAIL", v, str(e)[:160], flush=True)
