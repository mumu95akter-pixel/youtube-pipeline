"""Pexels B-roll used by aa/plan.py: one file per (key, index) (R7: never reused). HD download (>=1920 wide, smallest such),
then R4 transcode of up to 10 s with the era grade of the scene that uses it baked in. -> public/stock/aa_<key>_<idx>.mp4 ; meta out/.../px_used.json"""
import json, os, re, subprocess, sys, urllib.request
sys.path.insert(0, "aa")
from plan import E
from picks import PX
from people import PEOPLE
GRADE = {0: "eq=contrast=1.03:saturation=1.02,colorbalance=rs=.03:bs=-.03",
         1: "eq=contrast=0.97:saturation=0.88:gamma=1.02,colorbalance=rs=.06:gs=.02:bs=-.06:rh=.04:bh=-.05",
         2: "eq=contrast=1.06:saturation=1.07:brightness=.015,colorbalance=rs=.03:bs=-.02",
         3: "eq=contrast=1.04,colorbalance=rs=-.03:gs=.01:bs=.04:rh=.03:bh=-.03",
         4: "eq=contrast=1.06:saturation=1.04,colorbalance=rs=.02:bs=.04:rm=.02:bm=.02"}
ERA = {p["scene"]: p["era"] for p in PEOPLE}
KEY = os.environ["PEXELS_API_KEY"]; S = open("aa/.scratch").read().strip(); HD = f"{S}/pxhd"; os.makedirs(HD, exist_ok=True); os.makedirs("public/stock", exist_ok=True)
C = json.load(open("out/adult-actresses-then-vs-now/px_cands.json", encoding="utf-8"))
P = "out/adult-actresses-then-vs-now/px_used.json"; meta = json.load(open(P)) if os.path.exists(P) else {}
use = {}
for sc, e in E.items():
    for _, v in e["v"]:
        if v.startswith("X:"):
            k, _, i = v[2:].partition("#"); i = int(i) if i else PX[k]
            assert (k, i) not in use, f"duplicate Pexels asset {k}#{i} in {sc} and {use[(k, i)]}"
            use[(k, i)] = sc
for (k, i), sc in sorted(use.items(), key=lambda x: x[1]):
    name = f"aa_{k}_{i}"; out = f"public/stock/{name}.mp4"
    if name in meta and os.path.exists(out): continue
    c = C[k]["cands"][i]; dst = f"{HD}/{c['id']}.mp4"
    try:
        if not os.path.exists(dst):
            info = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.pexels.com/videos/videos/{c['id']}", headers={"Authorization": KEY, "User-Agent": "Mozilla/5.0"}), timeout=30))
            fs = [x for x in info["video_files"] if (x.get("width") or 0) >= 1920 and x["file_type"] == "video/mp4"] or [max(info["video_files"], key=lambda x: x.get("width") or 0)]
            f = min(fs, key=lambda x: x["width"] * (x.get("height") or 1))
            with open(dst + ".part", "wb") as fo: fo.write(urllib.request.urlopen(urllib.request.Request(f["link"], headers={"User-Agent": "Mozilla/5.0"}), timeout=600).read())
            os.replace(dst + ".part", dst)
        vf = f"fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,{GRADE[ERA.get(sc, 0)]},format=yuv420p"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", dst, "-t", "10", "-vf", vf, "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-r", "30", "-g", "30",
                        "-keyint_min", "30", "-sc_threshold", "0", "-movflags", "+faststart", "-an", out], check=True)
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
        meta[name] = dict(file=out[7:], key=k, idx=i, scene=sc, dur=d, pexels_id=c["id"], src=c["url"], creator=c["user"], creator_url=c["user_url"])
        json.dump(meta, open(P, "w"), indent=1); print("ok", name, sc, round(d, 1), flush=True)
    except Exception as e: print("FAIL", name, str(e)[:150], flush=True)
print("pexels used:", len(use))
