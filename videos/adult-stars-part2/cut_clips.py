"""Clip windows used by plan.py -> public/clips/as2_sceneNN_<name>.mp4 (B2: 1920x1080, 30 fps, yuv420p, x264 crf 18, gop 30, no audio).
Crop (chyrons/logos out, S1/S2/S7) and usable range from plan.WIN are baked in. The first 0.5 s is a handle (the slot starts 15 frames in).
Meta -> out/adult-stars-part2/clips_cut.json"""
import json, os, subprocess, sys
sys.path.insert(0, "videos/adult-stars-part2")
from plan import E, WIN
SRC = "out/adult-stars-part2/windows"; os.makedirs("public/clips", exist_ok=True)
P = "out/adult-stars-part2/clips_cut.json"; meta = json.load(open(P, encoding="utf-8")) if os.path.exists(P) else {}
CM = json.load(open("out/adult-stars-part2/clips_meta.json", encoding="utf-8"))
SRCOF = {k: (vid, m) for vid, m in CM.items() for k in (m.get("windows") or {})}
dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
used = {}
for sc, L in E.items():
    for _, v in L:
        if v.startswith("W:"): used.setdefault(v[2:], sc)
for k, sc in sorted(used.items(), key=lambda x: x[1]):
    name = k.split("_", 1)[1]; out = f"public/clips/as2_scene{sc}_{name}.mp4"
    if k in meta and os.path.exists(out) and json.dumps(meta[k].get("cfg")) == json.dumps(WIN.get(k, {})): continue
    c = WIN.get(k, {}); src = f"{SRC}/{k}.mp4"; a, b = c.get("rng", (0.0, dur(src)))
    vf = []
    if c.get("crop"):
        x0, y0, x1, y1 = c["crop"]; vf.append(f"crop=iw*{x1-x0:.3f}:ih*{y1-y0:.3f}:iw*{x0:.3f}:ih*{y0:.3f}")
    vf += ["fps=30", "scale=1920:1080:force_original_aspect_ratio=increase", "crop=1920:1080", "setsar=1", "format=yuv420p"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-i", src, "-t", f"{b-a:.3f}", "-vf", ",".join(vf), "-c:v", "libx264", "-crf", "18",
                    "-preset", "medium", "-r", "30", "-g", "30", "-keyint_min", "30", "-sc_threshold", "0", "-movflags", "+faststart", "-an", out], check=True)
    vid, m = SRCOF.get(k, (None, {}))
    w = (m.get("windows") or {}).get(k, [0, 0])
    meta[k] = dict(file=out[7:], scene=sc, dur=dur(out), handle=0.5, cfg=c, yt=vid, url=f"https://www.youtube.com/watch?v={vid}" if vid else None,
                   channel=m.get("channel"), title=m.get("title"), src_in=w[0] + a, src_out=w[0] + b)
    json.dump(meta, open(P, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("ok", out, round(meta[k]["dur"], 1), flush=True)
print("clips:", len(used))
