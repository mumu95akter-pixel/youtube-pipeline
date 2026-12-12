"""90s Supermodels: YouTube clip work, ONE clip at a time, local only (never in Actions).

    python tools/as2_clips.py meta                 # channel | title | length for every link (no download)
    python tools/as2_clips.py get ID               # download ONE video, make an overview sheet, keep the file in tmp/dl
    python tools/as2_clips.py sheet ID START END   # 1 fps sheet of START-END s of the download in tmp/dl
    python tools/as2_clips.py window ID KEY START END   # B2 transcode (audio kept) of START-END -> out/.../windows/KEY.mp4
    python tools/as2_clips.py done ID              # delete the full download (before the next clip)
    python tools/as2_clips.py skip ID "reason"     # record a skipped video

State: out/supermodels-90s/clips_meta.json. Sheets: out/supermodels-90s/clip_sheets/.
"""
import glob
import json
import math
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "out", "supermodels-90s")
DL = os.path.join(ROOT, "tmp", "dl")
WIN = os.path.join(OUT, "windows")
SHEETS = os.path.join(OUT, "clip_sheets")
META = os.path.join(OUT, "clips_meta.json")
IDS = os.path.join(OUT, "clip_ids.json")

B2 = ("fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,"
      "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p")
COLS, TW, TH, LAB = 8, 300, 168, 22
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def load(p, d):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d


def save_meta(m):
    os.makedirs(OUT, exist_ok=True)
    json.dump(m, open(META, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def url(vid):
    return f"https://www.youtube.com/watch?v={vid}"


def font(sz):
    for n in ("arialbd.ttf", "arial.ttf", "msgothic.ttc"):
        try:
            return ImageFont.truetype(n, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def ytdlp_info(vid):
    p = subprocess.run(["yt-dlp", "--no-warnings", "--encoding", "utf-8", "--skip-download", "--print",
                        "%(channel)s|%(uploader_id)s|%(duration)s|%(height)s|%(title)s", url(vid)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV, timeout=60)
    if p.returncode:
        return {"error": (p.stderr.strip().splitlines() or ["?"])[-1][:200]}
    ch, upl, dur, h, title = (p.stdout.strip().split("|", 4) + [""] * 5)[:5]
    return {"channel": ch, "uploader": upl, "duration": int(float(dur)) if dur not in ("", "NA") else None,
            "height": h, "title": title}


def cmd_meta():
    ids = load(IDS, [])
    meta = load(META, {})
    for e in ids:
        vid = e["id"]
        if vid in meta and ("channel" in meta[vid] or "error" in meta[vid]):
            continue
        try:
            info = ytdlp_info(vid)
        except subprocess.TimeoutExpired:
            info = {"error": "yt-dlp timed out (60 s)"}
        meta[vid] = {**meta.get(vid, {}), **info, "scenes": e["scenes"], "backup": e["backup"]}
        save_meta(meta)
        d = info.get("duration")
        print(f"{','.join(e['scenes'])} {vid} | " + (f"ERROR {info['error']}" if "error" in info else
              f"{info['channel']} | {d // 60 if d else '?'}:{(d or 0) % 60:02d} | {info['height']}p | {info['title']}"),
              flush=True)


def src_path(vid):
    f = [x for x in glob.glob(os.path.join(DL, vid + ".*")) if not x.endswith(".part")]
    if not f:
        sys.exit(f"{vid}: not downloaded")
    return f[0]


def make_sheet(src, start, end, step, title, out, tw=TW, th=TH, cols=COLS):
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-to", str(end), "-i", src,
                        "-vf", f"fps=1/{step},setsar=1,scale={tw}:{th}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                               f"pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2", os.path.join(td, "f%05d.jpg")], check=True)
        frames = sorted(glob.glob(os.path.join(td, "f*.jpg")))
        rows = max(1, math.ceil(len(frames) / cols))
        head = 34
        img = Image.new("RGB", (cols * tw, head + rows * (th + LAB)), (14, 17, 23))
        d = ImageDraw.Draw(img)
        d.text((8, 7), title[:160], fill=(240, 240, 240), font=font(18))
        f = font(15)
        for i, fp in enumerate(frames):
            x, y = (i % cols) * tw, head + (i // cols) * (th + LAB)
            img.paste(Image.open(fp), (x, y))
            t = start + i * step
            d.text((x + 6, y + th + 2), f"{int(t) // 60}:{int(t) % 60:02d}", fill=(255, 210, 80), font=f)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        img.save(out, quality=80)
    return len(frames)


def cmd_get(vid, a=None, b=None):
    meta = load(META, {})
    os.makedirs(DL, exist_ok=True)
    have = [x for x in glob.glob(os.path.join(DL, vid + ".*")) if not x.endswith(".part")]
    for f in glob.glob(os.path.join(DL, "*")):  # one clip at a time: nothing else may be in tmp/dl
        if f not in have:
            os.remove(f)
    if have:
        print(f"{vid}: already downloaded, rebuilding the overview")
    sect = ["--download-sections", f"*{a}-{b}"] if a is not None else []
    if not have:
        subprocess.run(["yt-dlp", "--no-warnings", "-q", "-f", "bv*[height<=1080]+ba/b[height<=1080]", *sect,
                        "-o", os.path.join(DL, "%(id)s.%(ext)s"), url(vid)], check=True, timeout=540, env=ENV)
    src = src_path(vid)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                               capture_output=True, text=True).stdout.strip() or 0)
    m = meta.get(vid, {})
    # overview: about 64-96 frames across the whole video
    step = 1 if dur <= 96 else max(2, math.ceil(dur / 80))
    out = os.path.join(SHEETS, f"{vid}_overview.jpg")
    n = make_sheet(src, 0, dur, step, f"{vid} | {m.get('channel', '')} | {m.get('title', '')} | every {step}s", out)
    m.update(downloaded=True, src_duration=round(dur, 1), section=[a, b] if a is not None else None)
    meta[vid] = m
    save_meta(meta)
    print(f"{vid}: {dur:.0f}s, overview {n} frames every {step}s -> {out}")


def cmd_sheet(vid, a, b, step=1):
    src = src_path(vid)
    m = load(META, {}).get(vid, {})
    out = os.path.join(SHEETS, f"{vid}_{int(a)}-{int(b)}.jpg")
    n = make_sheet(src, float(a), float(b), float(step), f"{vid} | {m.get('channel', '')} | {a}-{b}s every {step}s",
                   out)
    print(f"{n} frames -> {out}")


def cmd_window(vid, key, a, b):
    src = src_path(vid)
    os.makedirs(WIN, exist_ok=True)
    out = os.path.join(WIN, key + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", src, "-vf", B2,
                    "-c:v", "libx264", "-crf", "18", "-r", "30", "-g", "30", "-keyint_min", "30",
                    "-sc_threshold", "0", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                    "-movflags", "+faststart", out], check=True)
    meta = load(META, {})
    meta.setdefault(vid, {}).setdefault("windows", {})[key] = [float(a), float(b)]
    save_meta(meta)
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=codec_name,pix_fmt,avg_frame_rate,width,height", "-of", "csv=p=0", out],
                       capture_output=True, text=True).stdout.strip()
    print(f"{key}: {out} [{p}] {os.path.getsize(out) / 1e6:.1f} MB")


def cmd_done(vid):
    for f in glob.glob(os.path.join(DL, "*")):
        os.remove(f)
    meta = load(META, {})
    meta.setdefault(vid, {})["downloaded"] = False
    save_meta(meta)
    print(f"{vid}: download deleted")


def cmd_skip(vid, reason):
    meta = load(META, {})
    meta.setdefault(vid, {})["skip"] = reason
    save_meta(meta)
    print(f"{vid}: skipped ({reason})")


if __name__ == "__main__":
    c, *a = [x for x in sys.argv[1:] if x != "--"]
    {"meta": cmd_meta, "get": cmd_get, "sheet": cmd_sheet, "window": cmd_window, "done": cmd_done,
     "skip": cmd_skip}[c](*a)
