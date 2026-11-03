"""Prepare all media for the Trump Plaza render (LOCAL ONLY, never on Actions).
- YouTube cuts: from the scratch downloads, R3 transcode, 0.5s handles -> public/clips/trump_scene_XX_NN.mp4
- Pexels: HD file (smallest >=1920 wide), trimmed to slot need + 0.5s -> public/stock/trump_<slot>.mp4
- Images: -> public/assets/trump-plaza/img/<key>.jpg (max 2560 px, q90)
Writes out/trump-plaza/media.json (slot id -> file, handle, source, probe). Usage: python tp/media.py [maxStartSec]"""
import json, os, sys, subprocess, urllib.request, shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
S = open("tp/.scratch").read().strip(); O = "out/trump-plaza"
LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 1e9
KEY = os.environ["PEXELS_API_KEY"]; H = 0.5
VF = "fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p"
d = json.load(open(f"{O}/slot_map.json")); slots = d["slots"]
IMG = json.load(open(f"{O}/img_cands.json"))
for p in ("public/clips", "public/stock", "public/assets/trump-plaza/img", f"{S}/pxhd"): os.makedirs(p, exist_ok=True)
MP = f"{O}/media.json"; media = json.load(open(MP)) if os.path.exists(MP) else {}
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
FILL = ("[0:v]fps=30,split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=40:3,eq=brightness=-0.22:saturation=0.75[bg];"
        "[b]scale=1920:1080:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p[v]")
def narrow(src):
    w, h = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")[:2]
    return int(w) / int(h) < 1.6
def enc(src, ss, t, out, audio=True, fill=False):
    vf = ["-filter_complex", FILL, "-map", "[v]", "-map", "0:a?"] if fill else ["-vf", VF]
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, ss - 3):.3f}", "-i", src, "-ss", f"{min(3, ss):.3f}", "-t", f"{t:.3f}", *vf,
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", "30", "-g", "30", "-keyint_min", "30", "-sc_threshold", "0", "-movflags", "+faststart"]
    cmd += (["-c:a", "aac", "-ar", "48000", "-b:a", "160k"] if audio else ["-an"]) + ["-map_metadata", "-1", "-dn", out]
    subprocess.run(cmd, check=True)
def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,pix_fmt,r_frame_rate,avg_frame_rate,width,height", "-show_entries", "format=duration", "-of", "json", p], capture_output=True, text=True).stdout)
    s = j["streams"][0]; ok = s["codec_name"] == "h264" and s["pix_fmt"] == "yuv420p" and s["r_frame_rate"] == "30/1" and s["avg_frame_rate"] == "30/1" and (s["width"], s["height"]) == (1920, 1080)
    return {"ok": ok, "r": s["avg_frame_rate"], "pix": s["pix_fmt"], "dur": round(float(j["format"]["duration"]), 3)}
def has_audio(p): return bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())
num = {}
for s in slots:
    if s["type"] == "CLIP": num[s["scene"]] = num.get(s["scene"], 0) + 1; s["clipname"] = f"public/clips/trump_scene_{s['scene']:02d}_{num[s['scene']]:02d}.mp4"
import threading, time
LOCK = threading.Lock()
def do(s):
    for k in range(4):
        try: return _do(s)
        except Exception as e: print(s["id"], "retry", k, str(e)[:90], flush=True); time.sleep(5)
    print(s["id"], "GAVE UP", flush=True)
def _do(s):
    sid = s["id"]
    if s["start"] > LIMIT or (sid in media and media[sid].get("ok") and media[sid].get("asset") == s["asset"] and abs(media[sid].get("need", 0) - s["dur"]) < 0.01 and (s["type"] != "CLIP" or "fill" in media[sid])): return
    t = s["asset"].split(":")[0]; need = s["dur"]
    if t == "yt":
        f, ins = s["asset"][3:].split("@"); ins = float(ins); src = f"{S}/yt/{f}.mp4"; L = dur(src)
        a = max(0.0, ins - H); b = min(L, ins + need + H); out = s["clipname"]
        fill = narrow(src)   # 4:3 archive: blurred copy of itself fills the sides (baked in, one decode at render)
        prev = media.get(sid, {})
        if fill and not prev.get("fill") or not (os.path.exists(out) and probe(out)["ok"] and abs(probe(out)["dur"] - (b - a)) < 0.1): enc(src, a, b - a, out, has_audio(src), fill)
        m = {"file": out[7:], "handle": round(ins - a, 3), "src": f"https://www.youtube.com/watch?v={f[:11]}", "src_in": round(ins + (float(f[12:]) if len(f) > 12 else 0), 2), "fill": fill}
        if b - ins < need: m["short_by"] = round(need - (b - ins), 3)
    elif t == "px":
        c = s["px"]; dst = f"{S}/pxhd/{c['id']}.mp4"; out = f"public/stock/trump_{sid}.mp4"
        if os.path.exists(out) and probe(out)["ok"] and probe(out)["dur"] >= need - 0.02 and not os.path.exists(dst): dst = None
        if dst and not os.path.exists(dst):
            info = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.pexels.com/videos/videos/{c['id']}", headers={"Authorization": KEY, "User-Agent": "Mozilla/5.0"}), timeout=30))
            fs = [x for x in info["video_files"] if (x.get("width") or 0) >= 1920 and x["file_type"] == "video/mp4"]
            fsel = min(fs, key=lambda x: x["width"] * (x.get("height") or 1))
            with open(dst + ".part", "wb") as fo: fo.write(urllib.request.urlopen(urllib.request.Request(fsel["link"], headers={"User-Agent": "Mozilla/5.0"}), timeout=300).read())
            os.replace(dst + ".part", dst)
        L = dur(dst) if dst else probe(out)["dur"]
        if dst and not (os.path.exists(out) and probe(out)["ok"] and probe(out)["dur"] >= min(L, need + H) - 0.05): enc(dst, 0.0, min(L, need + H), out, False)
        m = {"file": out[7:], "handle": 0.0, "src": c["url"], "creator": c["user"], "pexels_id": c["id"]}
        if L < need: m["short_by"] = round(need - L, 3)
    elif t == "img":
        k = s["asset"][4:]; m = {"file": img(k)}
    else: return
    if t in ("yt", "px"): m.update(probe(f"public/{m['file']}"))
    else: m["ok"] = True
    m["asset"] = s["asset"]; m["need"] = need; media[sid] = m
    with LOCK: json.dump(media, open(MP, "w"), indent=1)
    print(sid, t, "OK" if m["ok"] else "FAIL", m.get("r", ""), m.get("dur", ""), "need", need, flush=True)
def img(k):
    a, i = k.rsplit("_", 1); src = IMG[a][int(i)]["file"]; out = f"public/assets/trump-plaza/img/{k}.jpg"
    if not os.path.exists(out):
        im = Image.open(src).convert("RGB"); im.thumbnail((2560, 2560)); im.save(out, quality=90)
    return out[7:]
# graphics that use photos / logos
EXTRA = ["westin_0", "citi_logo_1", "katara_0", "columbus92_2", "trump90_1", "trump89_2", "kwek_old_3", "vanderbilt_3", "trump88b_8", "fifth85_0"]
for k in EXTRA[:-1]: img(k)
# images referenced by inset overlays
for s in slots:
    for o in s["ov"]:
        if o.startswith("inset:"): img(o[6:].split("@")[0])
with ThreadPoolExecutor(3) as ex: list(ex.map(lambda s: (lambda: do(s))() if True else None, slots))
json.dump(media, open(MP, "w"), indent=1)
bad = {k: v for k, v in media.items() if not v.get("ok")}; short = {k: v["short_by"] for k, v in media.items() if v.get("short_by")}
print("media:", len(media), "FAILED:", list(bad), "short:", short)
