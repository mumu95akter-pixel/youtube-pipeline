"""Pexels B-roll used by plan.py, one file per (key, pick) (never reused). Smallest >=1920 wide HD file, then B2 transcode of up to 10 s
(1920x1080, 30 fps, yuv420p, x264 crf 20, gop 30, no audio). -> public/stock/as2_<key>_<idx>.mp4 ; meta out/adult-stars-part2/px_used.json"""
import json, os, subprocess, sys, urllib.request
sys.path.insert(0, "videos/adult-stars-part2")
from plan import E, PX
KEY = os.environ["PEXELS_API_KEY"]; S = open("videos/adult-stars-part2/.scratch").read().strip(); HD = f"{S}/as2pxhd"; os.makedirs(HD, exist_ok=True); os.makedirs("public/stock", exist_ok=True)
C = json.load(open("out/adult-stars-part2/px_cands.json", encoding="utf-8"))
P = "out/adult-stars-part2/px_used.json"; meta = json.load(open(P)) if os.path.exists(P) else {}
use = {}
for sc, L in E.items():
    for _, v in L:
        if v.startswith("X:"):
            k, _, n = v[2:].partition("#"); i = PX[k][int(n) if n else 0]
            assert (k, i) not in use, f"duplicate {k}#{i} in {sc} and {use[(k, i)]}"; use[(k, i)] = sc
for (k, i), sc in sorted(use.items(), key=lambda x: x[1]):
    name = f"as2_{k}_{i}"; out = f"public/stock/{name}.mp4"
    if name in meta and os.path.exists(out): continue
    c = C[k]["cands"][i]; dst = f"{HD}/{c['id']}.mp4"
    try:
        if not os.path.exists(dst):
            info = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.pexels.com/videos/videos/{c['id']}", headers={"Authorization": KEY, "User-Agent": "Mozilla/5.0"}), timeout=30))
            fs = [x for x in info["video_files"] if (x.get("width") or 0) >= 1920 and x["file_type"] == "video/mp4"] or [max(info["video_files"], key=lambda x: x.get("width") or 0)]
            f = min(fs, key=lambda x: x["width"] * (x.get("height") or 1))
            with open(dst + ".part", "wb") as fo: fo.write(urllib.request.urlopen(urllib.request.Request(f["link"], headers={"User-Agent": "Mozilla/5.0"}), timeout=600).read())
            os.replace(dst + ".part", dst)
        vf = "fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,format=yuv420p"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", dst, "-t", "10", "-vf", vf, "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-r", "30", "-g", "30",
                        "-keyint_min", "30", "-sc_threshold", "0", "-movflags", "+faststart", "-an", out], check=True)
        os.remove(dst)
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
        meta[name] = dict(file=out[7:], key=k, idx=i, scene=sc, dur=d, pexels_id=c["id"], src=c["url"], creator=c["user"], creator_url=c["user_url"])
        json.dump(meta, open(P, "w"), indent=1); print("ok", name, sc, round(d, 1), flush=True)
    except Exception as e: print("FAIL", name, str(e)[:150], flush=True)
print("pexels used:", len(use), "done:", len(meta))
