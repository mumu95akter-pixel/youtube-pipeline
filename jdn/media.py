"""Final media for the Jaden Smith render (LOCAL ONLY, never on Actions).
- YouTube: download ONLY the picked window (+0.5s handles) at <=1080p, one clip at a time, R4 transcode (vertical/4:3 -> baked blur fill)
  -> public/clips/jaden_scene_XX_NN.mp4; the full-length source is never downloaded.
- Pexels: HD file, trimmed to the slot length + 0.5s -> public/stock/jaden_<slot>.mp4 (+ graphic panels).
Writes out/jennifer-lawrence/media.json (slot id -> file, handle, probe)."""
import json, os, sys, subprocess, urllib.request, glob, shutil, time
S = open("jdn/.scratch").read().strip(); O = "out/jaden-smith"; H = 0.5
KEY = os.environ["PEXELS_API_KEY"]
VF = "fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p"
FILL = ("[0:v]fps=30,split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=40:3,eq=brightness=-0.22:saturation=0.75[bg];"
        "[b]scale=1920:1080:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p[v]")
slots = json.load(open(f"{O}/slot_map.json"))["slots"]
import re; PX = json.load(open(f"{O}/px_cands.json"))
for p in ("public/clips", "public/stock", f"{S}/win", f"{S}/pxhd"): os.makedirs(p, exist_ok=True)
MP = f"{O}/media.json"; media = json.load(open(MP)) if os.path.exists(MP) else {}
def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,pix_fmt,r_frame_rate,avg_frame_rate,width,height", "-show_entries", "format=duration", "-of", "json", p], capture_output=True, text=True).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video"); a = any(s["codec_type"] == "audio" for s in j["streams"])
    ok = v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" and v["r_frame_rate"] == "30/1" and v["avg_frame_rate"] == "30/1" and (v["width"], v["height"]) == (1920, 1080)
    return {"ok": ok, "dur": round(float(j["format"]["duration"]), 3), "audio": a, "r": v["avg_frame_rate"], "pix": v["pix_fmt"]}
def wh(p):
    w, h = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(",")[:2]
    return int(w), int(h)
def enc(src, ss, t, out, audio=True, fill=False, blur=False, bleep=None):
    vc = (FILL[:-3] + ",gblur=sigma=24[v]") if (fill and blur) else FILL
    if blur and not fill: vc = "[0:v]" + VF + ",gblur=sigma=24[v]"
    vf = ["-filter_complex", vc, "-map", "[v]"] if (fill or blur) else ["-vf", VF]
    if audio and not (fill or blur): vf += ["-map", "0:v", "-map", "0:a?"]
    elif audio: vf += ["-map", "0:a?"]
    if audio and bleep:   # mute the swear and lay a 1 kHz bleep over it (times relative to the cut file)
        a, b = bleep; vf += ["-af", f"volume=enable='between(t,{a:.3f},{b:.3f})':volume=0"]
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, ss):.3f}", "-i", src, "-t", f"{t:.3f}", *vf, "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-r", "30", "-g", "30", "-keyint_min", "30", "-sc_threshold", "0", "-movflags", "+faststart"]
    cmd += (["-c:a", "aac", "-ar", "48000", "-b:a", "160k"] if audio else ["-an"]) + ["-map_metadata", "-1", "-dn", out]
    subprocess.run(cmd, check=True)
def ytwin(vid, a, b):
    """download only [a,b] of the source at <=1080p (one at a time). Returns local file whose t=0 is source time a."""
    out = f"{S}/win/{vid}_{a:.2f}_{b:.2f}.mp4"
    if os.path.exists(out): return out
    for k in range(4):
        r = subprocess.run([sys.executable, "-m", "yt_dlp", "-q", "--no-warnings", "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]", "--merge-output-format", "mp4",
                            "--download-sections", f"*{a:.2f}-{b:.2f}", "--force-keyframes-at-cuts", "-o", out, f"https://www.youtube.com/watch?v={vid}"], capture_output=True, text=True)
        if os.path.exists(out): return out
        print("  retry", vid, r.stderr[-200:], flush=True); time.sleep(8)
    raise RuntimeError(f"download failed {vid}")
num = {}
for s_ in list(slots):
    if s_["asset"] == "gfx:parissplit": slots.append(dict(id="panel-08-lamy", type="PANEL", asset="yt:s_Ym0g0Dgqc@18.0", dur=s_["dur"], note="mute; R7b", ov=[], scene=8))
for pid, a_, d_ in (("panel-02-courthouse", "px:courthouse#0", 3.0), ("panel-02-stage", "px:stage_spot#0", 3.0), ("panel-05-hallway", "px:school_hallway#0", 4.5)):
    slots.append(dict(id=pid, type="PANEL", asset=a_, dur=d_, note="", ov=[], scene=0))
for s in slots:
    if s["type"] == "CLIP": num[s["scene"]] = num.get(s["scene"], 0) + 1; s["clipname"] = f"public/clips/jaden_scene_{s['scene']:02d}_{num[s['scene']]:02d}.mp4"
for s in slots:
    sid = s["id"]; t = s["asset"].split(":")[0]; need = s["dur"]
    if t not in ("yt", "px"): continue
    if sid in media and media[sid].get("ok") and media[sid].get("asset") == s["asset"] and abs(media[sid].get("need", 0) - need) < 0.02: continue
    try:
        if t == "yt":
            vid, ins = s["asset"][3:].split("@"); ins = float(ins); a = max(0.0, ins - H); b = ins + need + H
            win = ytwin(vid, a, b); w, h = wh(win); fill = w / h < 1.6; out = s.get("clipname") or f"public/clips/jaden_{sid}.mp4"
            bm = re.search(r"bleep:([\d.]+)-([\d.]+)", s["note"]); bl = (float(bm.group(1)) - a, float(bm.group(2)) - a) if bm else None
            enc(win, 0.0, b - a, out, bool(s.get("bite")), fill, blur="blur" in s["ov"], bleep=bl)
            m = {"file": out[7:], "handle": round(ins - a, 3), "src": f"https://www.youtube.com/watch?v={vid}", "src_in": ins, "src_w": w, "src_h": h, "fill": fill, "bite": bool(s.get("bite"))}
        else:
            k, i = (s["asset"].split("=", 1)[1] if s["asset"].startswith("gfx:") else s["asset"][3:]).split("#"); c = PX[k]["cands"][int(i)]
            dst = f"{S}/pxhd/{c['id']}.mp4"; out = f"public/stock/jaden_{sid}.mp4"
            if not os.path.exists(dst):
                info = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.pexels.com/videos/videos/{c['id']}", headers={"Authorization": KEY, "User-Agent": "Mozilla/5.0"}), timeout=30))
                fs = [x for x in info["video_files"] if (x.get("width") or 0) >= 1920 and x["file_type"] == "video/mp4"]
                fsel = min(fs, key=lambda x: x["width"] * (x.get("height") or 1))
                with open(dst + ".part", "wb") as fo: fo.write(urllib.request.urlopen(urllib.request.Request(fsel["link"], headers={"User-Agent": "Mozilla/5.0"}), timeout=600).read())
                os.replace(dst + ".part", dst)
            L = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst], capture_output=True, text=True).stdout)
            enc(dst, 0.0, min(L, need + H), out, False)
            m = {"file": out[7:], "handle": 0.0, "src": c["url"], "creator": c["user"], "creator_url": c["user_url"], "pexels_id": c["id"]}
            if L < need: m["short_by"] = round(need - L, 3)
        m.update(probe("public/" + m["file"])); m["asset"] = s["asset"]; m["need"] = need; media[sid] = m
        if t == "yt" and m["dur"] < need + m["handle"] - 0.05: m["short_by"] = round(need + m["handle"] - m["dur"], 3)
        json.dump(media, open(MP, "w"), indent=1)
        print(sid, t, "OK" if m["ok"] else "FAIL", m["dur"], "need", need, "fill" if m.get("fill") else "", flush=True)
    except Exception as e: print(sid, "ERROR", str(e)[:200], flush=True)
bad = {k: v for k, v in media.items() if not v.get("ok")}; short = {k: v["short_by"] for k, v in media.items() if v.get("short_by")}
print("media:", len(media), "FAILED:", list(bad), "short:", short)
