"""Final media for the Warren Buffett render (LOCAL ONLY, never on Actions).
- yt slots (incl. bites): cut from the local full source -> public/clips/wb_XX_NN.mp4
  R2: 30 fps, 1920x1080 pad, yuv420p, libx264 crf 16, g 30. Audio only on bite clips (aac 48k, -16 LUFS).
  BBC caption crop (bbc_doors, get_carter). Sources under 300 px tall become an inset on a blurred fill.
  Bite pictures: if the source cuts to another shot inside the 0.2 s handle, the last frame before the cut is held.
- bite audio [a,b] -> public/audio/wb_bites/<key>.wav, -16 LUFS (two-pass loudnorm, linear) + 20 ms fades.
- px slots: Pexels HD, trimmed -> public/clips/wb_XX_NN.mp4 (same name series).
Writes out/warren-buffett/media.json (slot id -> file, probe)."""
import json, os, re, subprocess, sys, urllib.request
S = open("videos/warren-buffett/.scratch").read().strip(); O = "out/warren-buffett"
KEY = os.environ.get("PEXELS_API_KEY", "")
TL = json.load(open("public/data/timeline.json", encoding="utf-8"))
slots = json.load(open(f"{O}/slot_map.json", encoding="utf-8"))["slots"]
PX = json.load(open(f"{O}/px_cands.json"))
CROP = set()
for p in ("public/clips", "public/audio/wb_bites", f"{S}/pxhd"): os.makedirs(p, exist_ok=True)
MP = f"{O}/media.json"; media = json.load(open(MP)) if os.path.exists(MP) else {}
VF = "scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1"
INSET = ("split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30:3,eq=brightness=-0.25:saturation=0.7[bg];"
         "[b]scale=-2:760:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1")
FILL = ("split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30:3,eq=brightness=-0.25:saturation=0.7[bg];"
        "[b]scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1")
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-color_range", "tv", "-r", "30", "-g", "30", "-keyint_min", "30",
       "-sc_threshold", "0", "-movflags", "+faststart", "-map_metadata", "-1", "-dn"]
def run(a): return subprocess.run(a, capture_output=True, text=True)
def source(vid, ins):
    """full local file, else a downloaded section <vid>_<start>.mp4 that covers ins (dl_sections.py); returns (path, section start)"""
    if os.path.exists(f"{S}/yt/{vid}.mp4"): return f"{S}/yt/{vid}.mp4", 0.0
    secs = sorted(float(f[len(vid) + 1:-4]) for f in os.listdir(f"{S}/yt") if f.startswith(vid + "_") and f.endswith(".mp4"))
    st = max([x for x in secs if x <= ins + 0.5], default=None)
    if st is None: raise SystemExit(f"no local source for {vid} @ {ins}")
    return f"{S}/yt/{vid}_{int(st)}.mp4", st
def wh(p):
    w, h = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", p]).stdout.strip().split(",")[:2]
    return int(w), int(h)
def dur(p): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout)
def probe(p):
    j = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,pix_fmt,avg_frame_rate,width,height,sample_rate",
                        "-show_entries", "format=duration", "-of", "json", p]).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video"); a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    ok = v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" and v["avg_frame_rate"] == "30/1" and (v["width"], v["height"]) == (1920, 1080)
    return {"ok": ok, "dur": round(float(j["format"]["duration"]), 3), "audio": bool(a), "sr": a and a.get("sample_rate")}
def cuts(src, a, b):
    """scene-change times (source seconds) inside [a,b]"""
    r = run(["ffmpeg", "-v", "info", "-ss", f"{max(0, a):.3f}", "-i", src, "-t", f"{b - a:.3f}", "-an", "-vf", "scdet=threshold=12", "-f", "null", "-"]).stderr
    return [max(0, a) + float(x) for x in re.findall(r"lavfi\.scd\.time: ([\d.]+)", r)]
# C6: burned-in broadcaster text that is not in the narration is cropped out (fractions x0, y0, x1, y1; 16:9 boxes)
BOX = {"SzsiPXLwCBI": (0.15, 0.10, 0.85, 0.80),   # YAPSS header + logo (top), burned captions (bottom)
       "BXYjgKylAKE": (0.19, 0.00, 0.90, 0.71),   # CBS "The Giving Pledge / 60 Minutes profiles…" banner, 60 Minutes logo
       "mwva_Z0IYbw": (0.13, 0.00, 0.82, 0.69)}   # Fox Business "The Richest Minds / Sponsored by" banner (top at 0.72) + foxbusiness.com bar
def vchain(src, crop, w, h, vid=None):
    pre = "fps=30," + ("crop=1422:800:249:0," if crop else "")
    if vid in BOX:
        x0, y0, x1, y1 = BOX[vid]
        return f"[0:v]fps=30,crop=iw*{x1-x0:.4f}:ih*{y1-y0:.4f}:iw*{x0:.4f}:ih*{y0:.4f},scale=1920:1080:flags=lanczos,setsar=1,scale=out_range=tv,format=yuv420p[v]"
    if crop: return f"[0:v]{pre}scale=1920:1080:flags=lanczos,setsar=1,scale=out_range=tv,format=yuv420p[v]"
    if h < 300: return f"[0:v]{pre}{INSET},scale=out_range=tv,format=yuv420p[v]"
    if w / h < 1.6: return f"[0:v]{pre}{FILL},scale=out_range=tv,format=yuv420p[v]"
    return f"[0:v]{pre}{VF},scale=out_range=tv,format=yuv420p[v]"
def loudnorm(src, a, b, out, target=-16.0):
    base = ["ffmpeg", "-y", "-v", "info", "-ss", f"{a:.3f}", "-i", src, "-t", f"{b - a:.3f}", "-vn"]
    r = run(base + ["-af", f"loudnorm=I={target}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    d = b - a
    af = (f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000,"
          f"afade=t=in:d=0.02,afade=t=out:st={max(0, d - 0.02):.3f}:d=0.02")
    subprocess.run(base + ["-af", af, "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", out], check=True, capture_output=True)
    chk = run(["ffmpeg", "-v", "info", "-i", out, "-af", "ebur128", "-f", "null", "-"]).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", chk)
    return float(I[-1]) if I else None
num = {}
for s in slots:
    t = s["asset"].split(":")[0]
    if t in ("yt", "px"):
        num[s["scene"]] = num.get(s["scene"], 0) + 1; s["clipname"] = f"public/clips/wb_{s['scene']:02d}_{num[s['scene']]:02d}.mp4"
FORCE = "--force" in sys.argv
for s in slots:
    t = s["asset"].split(":")[0]
    if t not in ("yt", "px"): continue
    sid = f"{s['anchor']}@{s['start']:.2f}"; need = s["dur"]; out = s["clipname"]
    if not FORCE and sid in media and media[sid].get("ok") and media[sid].get("asset") == s["asset"] and abs(media[sid]["need"] - need) < 0.02 and os.path.exists(out)        and media[sid].get("box") == (list(BOX[s["asset"][3:].split("@")[0]]) if t == "yt" and s["asset"][3:].split("@")[0] in BOX else None): continue
    try:
        if t == "yt":
            vid, ins = s["asset"][3:].split("@"); ins = float(ins); src, base = source(vid, ins); ins -= base; w, h = wh(src)
            bite = s.get("bite"); crop = bool(bite) and bite["key"] in CROP
            if bite: bite = dict(bite, a=bite["a"] - base, b=bite["b"] - base)
            a0 = max(0.0, ins); lead = a0 - ins                   # negative in-point (bbc_breaking): pad the head with the first frame
            end = min(ins + need, dur(src) - 0.05)
            hold_head, hold_tail = lead, (ins + need) - end
            if bite:                                               # keep the bite picture on one shot inside the 0.2 s handles
                c = cuts(src, a0, end)
                head = [x for x in c if x < bite["a"] + 0.05 and x > a0 + 0.01]
                tail = [x for x in c if x > bite["b"] - 0.05]
                if head: hold_head += head[-1] - a0; a0 = head[-1]
                if tail: hold_tail += end - tail[0]; end = tail[0] - 1 / 30
            vf = vchain(src, crop, w, h, vid)
            if hold_head > 0.001 or hold_tail > 0.001:
                vf = vf[:-3] + f",tpad=start_mode=clone:start_duration={hold_head:.3f}:stop_mode=clone:stop_duration={hold_tail:.3f}[v]"
            cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{a0:.3f}", "-t", f"{end - a0:.3f}", "-i", src, "-filter_complex", vf, "-map", "[v]"]
            m = {"src": f"https://www.youtube.com/watch?v={vid}", "src_in": ins + base, "src_wh": [w, h], "crop": crop, "inset": h < 300 and not crop,
                 "hold": [round(hold_head, 3), round(hold_tail, 3)], "box": list(BOX[vid]) if vid in BOX else None}
            if bite:   # audio: the bite itself, -16 LUFS, placed at its offset inside the picture
                wav = f"public/audio/wb_bites/{bite['key']}.wav"; m["bite_lufs"] = loudnorm(src, bite["a"], bite["b"], wav); m["bite_wav"] = wav[7:]
                off = bite["a"] - ins
                cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{a0:.3f}", "-t", f"{end - a0:.3f}", "-i", src, "-i", wav, "-filter_complex",
                       vf + f";[1:a]adelay={int(off * 1000)}:all=1,apad[a]", "-map", "[v]", "-map", "[a]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{need:.3f}"]
            else: cmd += ["-an", "-t", f"{need:.3f}"]
            subprocess.run(cmd + ENC + [out], check=True, capture_output=True)
        else:
            k, i = s["asset"][3:].split("#"); c = PX[k]["cands"][int(i)]; dst = f"{S}/pxhd/{c['id']}.mp4"
            if not os.path.exists(dst):
                info = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.pexels.com/videos/videos/{c['id']}", headers={"Authorization": KEY, "User-Agent": "Mozilla/5.0"}), timeout=30))
                fs = [x for x in info["video_files"] if (x.get("width") or 0) >= 1920 and x["file_type"] == "video/mp4"]
                fsel = min(fs, key=lambda x: x["width"] * (x.get("height") or 1))
                with open(dst + ".part", "wb") as fo: fo.write(urllib.request.urlopen(urllib.request.Request(fsel["link"], headers={"User-Agent": "Mozilla/5.0"}), timeout=600).read())
                os.replace(dst + ".part", dst)
            L = dur(dst); ss = max(0.0, min(1.0, L - need - 0.1))     # skip the first second (camera settle) when there is room
            hold = max(0.0, need - (L - ss))
            vf = f"[0:v]fps=30,{VF}" + (f",tpad=stop_mode=clone:stop_duration={hold:.3f}" if hold > 0 else "") + ",scale=out_range=tv,format=yuv420p[v]"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ss:.3f}", "-t", f"{need:.3f}", "-i", dst, "-t", f"{need:.3f}", "-filter_complex", vf, "-map", "[v]", "-an", *ENC, out], check=True, capture_output=True)
            m = {"src": c["url"], "creator": c["user"], "creator_url": c["user_url"], "pexels_id": c["id"], "hold": [0, round(hold, 3)]}
        m.update(probe(out)); m.update(file=out[7:], asset=s["asset"], need=need, scene=s["scene"], anchor=s["anchor"], bite=bool(s.get("bite")))
        if abs(m["dur"] - need) > 0.07: m["ok"] = False; m["err"] = f"duration {m['dur']} != {need}"
        media[sid] = m; json.dump(media, open(MP, "w"), indent=1)
        print(sid, out[13:], "OK" if m["ok"] else "FAIL " + m.get("err", ""), m["dur"], m.get("bite_lufs", ""), "hold" if any(m["hold"]) else "", flush=True)
    except subprocess.CalledProcessError as e: print(sid, "ERROR", (e.stderr or "")[-300:], flush=True)
    except Exception as e: print(sid, "ERROR", repr(e)[:300], flush=True)
for b in TL["inserts"]:
    if b.get("pic") != "quote": continue
    wav = f"public/audio/wb_bites/{b['key']}.wav"
    if FORCE or not os.path.exists(wav):
        src, base = source(b["vid"], b["a"]); I = loudnorm(src, b["a"] - base, b["b"] - base, wav); print("BITE audio", b["key"], I, flush=True)
live = {f"{s['anchor']}@{s['start']:.2f}" for s in slots if s["asset"].split(":")[0] in ("yt", "px")}
for k in list(media):
    if k not in live: del media[k]
json.dump(media, open(MP, "w"), indent=1)
bad = [k for k, v in media.items() if not v.get("ok")]
print("media:", len(media), "of", len(live), "FAILED:", bad)
