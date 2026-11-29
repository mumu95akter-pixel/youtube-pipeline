"""LOCAL ONLY (Actions never touches YouTube): download just the picked range (+0.5 s handles) at best <=1080p, then ONE ffmpeg pass:
crop (S3/S1) -> R4 scale/pad 1920x1080 30 fps yuv420p -> light era match grade -> scanlines+noise for pre-2005 TV -> libx264 crf 18, gop 30, -an.
Full downloads are deleted. -> public/clips/aa_scene_XX_NN.mp4 ; meta -> out/adult-actresses-then-vs-now/clips_cut.json"""
import json, os, subprocess, sys, glob
import yt_dlp
from yt_dlp.utils import download_range_func
sys.path.insert(0, "aa")
from clips import CL
from people import PEOPLE
S = open("aa/.scratch").read().strip(); TMP = f"{S}/cut"; os.makedirs(TMP, exist_ok=True); os.makedirs("public/clips", exist_ok=True)
ERA = {p["scene"]: p["era"] for p in PEOPLE}
LIGHT = {1: "eq=saturation=0.95,colorbalance=rs=.03:bs=-.03", 2: "eq=contrast=1.03:saturation=1.03", 3: "colorbalance=bs=.02:rh=.01",
         4: "eq=contrast=1.03,colorbalance=bm=.01"}
SCAN = "noise=alls=7:allf=t,drawgrid=w=0:h=4:t=1:c=black@0.22"
H = 0.5
P = "out/adult-actresses-then-vs-now/clips_cut.json"; meta = json.load(open(P)) if os.path.exists(P) else {}
n_per = {}
for vid, c in sorted(CL.items(), key=lambda kv: (kv[1]["sc"], kv[1]["a"])):
    sc = c["sc"]; n_per[sc] = n_per.get(sc, 0) + 1
    out = f"public/clips/aa_scene_{sc:02d}_{n_per[sc]:02d}.mp4"
    if vid in meta and os.path.exists(out): continue
    a0, b0 = max(0, c["a"] - H - 2), c["b"] + H + 2
    for f in glob.glob(f"{TMP}/{vid}.*"): os.remove(f)
    o = dict(quiet=True, no_warnings=True, format="bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]/bv*[height<=1080]+ba/b",
             merge_output_format="mp4", outtmpl=f"{TMP}/{vid}.%(ext)s", download_ranges=download_range_func(None, [(a0, b0)]), force_keyframes_at_cuts=True)
    try:
        with yt_dlp.YoutubeDL(o) as y: y.download(["https://www.youtube.com/watch?v=" + vid])
    except Exception as e: print("FAIL", vid, str(e)[:120]); continue
    src = next(iter(glob.glob(f"{TMP}/{vid}.mp4")), None)
    if not src: print("FAIL no file", vid); continue
    ss = c["a"] - H - a0; dur = (c["b"] - c["a"]) + 2 * H
    vf = []
    if c.get("crop"):
        x0, y0, x1, y1 = c["crop"]; vf.append(f"crop=iw*{x1-x0:.3f}:ih*{y1-y0:.3f}:iw*{x0:.3f}:ih*{y0:.3f}")
    vf += ["fps=30", "scale=1920:1080:force_original_aspect_ratio=decrease", "pad=1920:1080:(ow-iw)/2:(oh-ih)/2", "setsar=1", LIGHT[ERA.get(sc, 2)]]
    if c.get("scan"): vf.append(SCAN)
    vf.append("format=yuv420p")
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{ss:.3f}", "-i", src, "-t", f"{dur:.3f}", "-vf", ",".join(vf), "-c:v", "libx264", "-crf", "18", "-preset", "medium",
           "-r", "30", "-g", "30", "-keyint_min", "30", "-sc_threshold", "0", "-movflags", "+faststart", "-an", out]
    subprocess.run(cmd, check=True)
    os.remove(src)
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,avg_frame_rate,pix_fmt,width,height:format=duration",
                                    "-of", "json", out], capture_output=True, text=True).stdout)
    st = pr["streams"][0]; ok = st["codec_name"] == "h264" and st["avg_frame_rate"] == "30/1" and st["pix_fmt"] == "yuv420p"
    meta[vid] = dict(file=out[len("public/"):], scene=sc, src_in=c["a"], src_out=c["b"], handle=H, dur=float(pr["format"]["duration"]), ok=ok, note=c["note"],
                     url="https://www.youtube.com/watch?v=" + vid)
    json.dump(meta, open(P, "w"), indent=1)
    print(("OK " if ok else "BAD ") + out, vid, st["avg_frame_rate"], st["pix_fmt"], round(meta[vid]["dur"], 2), flush=True)
