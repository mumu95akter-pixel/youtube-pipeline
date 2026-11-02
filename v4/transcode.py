"""V4 rule B1/B2/B3: transcode every video asset to 30fps CFR h264 yuv420p, pre-trimmed to the exact
length its slot needs (no looping / freezing / speed change), then verify each output with ffprobe.
Usage: python v4/transcode.py SCRATCH_DIR [slot ...]   (no slots = all)"""
import json, os, sys, subprocess, urllib.request, math
from concurrent.futures import ThreadPoolExecutor
S = sys.argv[1]; ONLY = set(sys.argv[2:])
slots = json.load(open("v4/slot_map.json"))
cands = json.load(open("v4/px_cands.json"))
sys.path.insert(0, "v4"); from picks import PICKS
os.makedirs("public/stock", exist_ok=True); os.makedirs("public/clips", exist_ok=True)
for d in ("pxhd", "yt1080"): os.makedirs(f"{S}/{d}", exist_ok=True)
KEY = os.environ["PEXELS_API_KEY"]
VF = "fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p"
def enc(src, ss, dur, out):
    # re-encode (never -c copy) so the cut starts on an IDR; -ss after -i for frame accuracy
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", src, "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-vf", VF, "-c:v", "libx264", "-preset", "medium",
           "-crf", "18", "-r", "30", "-g", "30", "-keyint_min", "30", "-sc_threshold", "0", "-movflags", "+faststart", "-c:a", "aac", "-ar", "48000", "-b:a", "160k", out]
    subprocess.run(cmd, check=True)
def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,pix_fmt,r_frame_rate,avg_frame_rate,width,height,nb_frames:format=duration", "-of", "json", p], capture_output=True, text=True)
    j = json.loads(r.stdout); st = j["streams"][0]
    ok = st["codec_name"] == "h264" and st["pix_fmt"] == "yuv420p" and st["r_frame_rate"] == "30/1" and st["avg_frame_rate"] == "30/1" and st["width"] == 1920 and st["height"] == 1080
    return {"ok": ok, "codec": st["codec_name"], "pix_fmt": st["pix_fmt"], "r": st["r_frame_rate"], "avg": st["avg_frame_rate"], "size": f'{st["width"]}x{st["height"]}', "frames": st.get("nb_frames"), "dur": float(j["format"]["duration"])}
def api(path):
    return json.load(urllib.request.urlopen(urllib.request.Request("https://api.pexels.com" + path, headers={"Authorization": KEY, "User-Agent": "Mozilla/5.0"}), timeout=30))
def fetch(url, dst):
    if not os.path.exists(dst):
        with open(dst, "wb") as f: f.write(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=180).read())
    return dst
# in-clip start offsets (seconds into the SOURCE) for clips; length always = slot need (+3 frames tail, never shown)
K3 = {"6": ("k3_02_03", 1.0), "24": ("k3_02_04", 3.5), "25": ("k3_02_03", 3.8), "31": ("k3_04_02", 1.0), "38b": ("k3_03_04", 0.0), "76": ("k3_05_01", 0.5), "77": ("k3_05_02", 0.0),
      "89+90": ("k3_06_01", 0.0), "95b": ("k3_06_04", 0.0), "108": ("k3_01_03", 0.0), "111": ("k3_06_07", 0.0), "112": ("k3_06_06", 3.4), "115a": ("k3_07_01", 0.0)}
# fresh YouTube sections (1080p), start = line start minus 0.4s so the spoken moment sits inside the shot
YT = {"11": ("3ZbbL2ySDAo", 223.5, 230.0, 224.6), "28": ("3ZbbL2ySDAo", 245.0, 252.5, 246.4), "29": ("3ZbbL2ySDAo", 300.0, 305.5, 301.2),
      "63a": ("VWhb9YJII5I", 35.0, 40.5, 36.0), "92b": ("vCsXkmacrv0", 8.0, 13.0, 9.0)}
LOGP = "v4/transcode_log.json"
DONE = json.load(open(LOGP)) if os.path.exists(LOGP) else {}
log = {}
import time, threading
LOCK = threading.Lock()
def sid(k): return k.replace("+", "_")
def _do(s):
    k = s["slot"]
    if ONLY and k not in ONLY: return
    if k in DONE and DONE[k]["ok"]: return
    tail = 0.1; need = s["need"]
    # clip shorter than slot by <=0.15s is handled in the timeline (next cut moves earlier); cap here
    if s["type"] in ("PX", "ABS"):
        c = cands[k]["cands"][PICKS[k][0]]
        info = api(f"/videos/videos/{c['id']}")
        fs = [f for f in info["video_files"] if f.get("width") and f["width"] >= 1920 and f["file_type"] == "video/mp4"]
        f = min(fs, key=lambda f: f["width"] * (f.get("height") or 1))
        src = fetch(f["link"], f"{S}/pxhd/{c['id']}.mp4"); out = f"public/stock/v4_{sid(k)}.mp4"
        avail = c["dur"]; length = min(need + tail, avail)
        enc(src, 0.0, length, out); meta = {"source": c["url"], "creator": c["user"], "src_fps": f.get("fps"), "src_size": f'{f["width"]}x{f["height"]}'}
    elif s["type"] == "CLIP" and k in K3:
        n, ss = K3[k]; src = f"public/clips/{n}.mp4"; out = f"public/clips/v4_{sid(k)}.mp4"
        avail = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout) - ss
        length = min(need + tail, avail); enc(src, ss, length, out); meta = {"source": src, "in": ss}
    elif s["type"] == "CLIP" and k in YT:
        vid, a, b, ss = YT[k]; dl = f"{S}/yt1080/{vid}_{a}-{b}.mp4"
        if not os.path.exists(dl):
            subprocess.run(["yt-dlp", "-q", "-f", "bv*[height<=1080]", "--download-sections", f"*{a}-{b}", "--force-keyframes-at-cuts", "-o", dl, f"https://www.youtube.com/watch?v={vid}"], check=True)
        out = f"public/clips/v4_{sid(k)}.mp4"; rel = ss - a
        length = min(need + tail, b - ss); enc(dl, rel, length, out); meta = {"source": f"https://www.youtube.com/watch?v={vid}", "in": ss}
    else: return
    p = probe(out); p.update(meta); p["slot"] = k; p["need"] = need; p["short_by"] = round(max(0, need - p["dur"]), 3); log[k] = p
    with LOCK:
        DONE[k] = p; json.dump(DONE, open(LOGP, "w"), indent=1)
    print(k, "OK" if p["ok"] else "FAIL", p["r"], p["size"], f'{p["dur"]:.2f}s need {need}', flush=True)
def do(s):
    for a in range(5):
        try: return _do(s)
        except Exception as e:
            print(s["slot"], "retry", a, str(e)[:80], flush=True); time.sleep(6)
    print(s["slot"], "GAVE UP", flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(do, slots))
old = DONE
bad = [k for k, v in old.items() if not v["ok"]]; short = {k: v["short_by"] for k, v in old.items() if v["short_by"] > 0.001}
print("transcoded", len(log), "total logged", len(old), "FAILED:", bad, "short:", short)
