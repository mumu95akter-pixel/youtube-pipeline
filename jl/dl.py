"""Download REVIEW copies (<=360p mp4) one at a time into SCRATCH/yt/<id>.mp4. Long sources: sections only."""
import json, os, yt_dlp
from yt_dlp.utils import download_range_func
S = open("jl/.scratch").read().strip(); D = f"{S}/yt"; os.makedirs(D, exist_ok=True)
M = [m for m in json.load(open("out/jennifer-lawrence/clipmeta.json")) if "error" not in m]
SECT = {"PC_McqweUyY": [(0, 240)]}
for m in M:
    v = m["id"]; out = f"{D}/{v}.mp4"
    if os.path.exists(out): continue
    o = dict(quiet=True, no_warnings=True, format="bv*[height<=360][ext=mp4]+ba[ext=m4a]/b[height<=360]/wv*+ba/w", merge_output_format="mp4", outtmpl=f"{D}/{v}.%(ext)s")
    if v in SECT: o.update(download_ranges=download_range_func(None, SECT[v]), force_keyframes_at_cuts=True)
    try:
        with yt_dlp.YoutubeDL(o) as y: y.download(["https://www.youtube.com/watch?v=" + v])
        print("OK", v, os.path.getsize(out) // 1_000_000, "MB", flush=True)
    except Exception as e: print("FAIL", v, str(e)[:150], flush=True)
