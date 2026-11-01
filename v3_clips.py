"""V3 clip cutter — trims V2 kim_scene_*.mp4 clips to ≤8s.

Writes to public/clips/k3_XX_NN.mp4 (k3_ prefix avoids conflicts with
St Helena scene_XX files already in that folder).

Dialogue bites use ASR timestamps to centre on the key line.
Singapore Short (kim_scene_06_04) gets blur-pad to 16:9.

Usage: py v3_clips.py
"""
import subprocess, os, json, sys

SRC = "public/clips"
DST = "public/clips"
os.makedirs(DST, exist_ok=True)

# ── Cut definitions ───────────────────────────────────────────────────────────
# (src_file, ss, duration, dst_file, blur_pad_16x9)
CUTS = [
    # Scene 01 — Uganda open + Lewis "girlfriend" intro
    ("kim_scene_01_01.mp4",  0.0,  8.0, "k3_01_01.mp4", False),  # Uganda AP b-roll
    ("kim_scene_01_02.mp4", 62.0,  7.0, "k3_01_02.mp4", False),  # Kimmel "I am traumatized"
    ("kim_scene_01_03.mp4",  0.0,  7.5, "k3_01_03.mp4", False),  # Lewis "fast lane / new pit crew"
    # Scene 02 — The book, Van Meter, Kimmel
    ("kim_scene_02_01.mp4",  0.0,  8.0, "k3_02_01.mp4", False),  # Van Meter "Citizen Kim"
    ("kim_scene_02_02.mp4",  0.0,  7.5, "k3_02_02.mp4", False),  # Kimmel DTS "praying to get kicked off"
    ("kim_scene_02_03.mp4",  0.0,  8.0, "k3_02_03.mp4", False),  # News "biography"
    ("kim_scene_02_04.mp4",  0.0,  7.5, "k3_02_04.mp4", False),  # ABC News "bombshells"
    # Scene 03 — Uganda 2018
    ("kim_scene_03_01.mp4",  0.0,  8.0, "k3_03_01.mp4", False),  # BBC Uganda
    ("kim_scene_03_02.mp4",  0.0,  8.0, "k3_03_02.mp4", False),  # TIME Uganda presser
    ("kim_scene_03_04.mp4",  0.0,  8.0, "k3_03_04.mp4", False),  # Nile safari
    # Scene 04 — Kanye / closet / Bianca
    ("kim_scene_04_01.mp4",  0.0,  8.0, "k3_04_01.mp4", False),  # E! closet makeover
    ("kim_scene_04_02.mp4",  0.0,  7.5, "k3_04_02.mp4", False),  # KUWTK Kanye
    # Scene 05 — Met Gala / Marilyn
    ("kim_scene_05_01.mp4",  0.0,  7.0, "k3_05_01.mp4", False),  # Met Gala arrival
    ("kim_scene_05_02.mp4",  0.0,  8.0, "k3_05_02.mp4", False),  # Marilyn dress defence
    # Scene 06 — F1 / Lewis / girlfriend
    ("kim_scene_06_01.mp4",  0.0,  6.0, "k3_06_01.mp4", False),  # Super Bowl
    ("kim_scene_06_02.mp4",  0.0,  6.0, "k3_06_02.mp4", False),  # Tokyo Ferrari ride
    ("kim_scene_06_04.mp4",  0.0,  6.0, "k3_06_04.mp4", True),   # Singapore (vertical→16:9)
    ("kim_scene_06_05.mp4",  0.0,  8.0, "k3_06_05.mp4", False),  # Brundle grid-walk setup
    ("kim_scene_06_06.mp4", 11.0,  7.0, "k3_06_06.mp4", False),  # Lewis "called Kim his girlfriend"
    ("kim_scene_06_07.mp4",  0.0,  8.0, "k3_06_07.mp4", False),  # Chicago + Halo
    # Scene 07 — All's Fair / Mexico City
    ("kim_scene_07_01.mp4",  0.0,  8.0, "k3_07_01.mp4", False),  # All's Fair S2 trailer
    ("kim_scene_07_02.mp4",  0.0,  7.5, "k3_07_02.mp4", False),  # Kimmel callback
]

# ── helpers ───────────────────────────────────────────────────────────────────

def blur_pad_filter():
    """16:9 blur-pad for vertical (9:16) source."""
    return (
        "[0:v]split=2[fg][bg];"
        "[bg]scale=1920:1080,gblur=sigma=30[blurred];"
        "[fg]scale=-1:1080[scaled];"
        "[blurred][scaled]overlay=(W-w)/2:(H-h)/2"
    )

def simple_filter():
    """Scale + pad to 1920x1080 while preserving AR (letterbox)."""
    return "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2"

def run_cut(src_path, ss, t, dst_path, blur_pad):
    if os.path.exists(dst_path):
        print(f"  skip (exists): {os.path.basename(dst_path)}", flush=True)
        return True

    if not os.path.exists(src_path):
        print(f"  MISSING src: {src_path}", flush=True)
        return False

    if blur_pad:
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(ss), "-i", src_path, "-t", str(t),
            "-filter_complex", blur_pad_filter(),
            "-map", "[scaled]",       # video from overlay output
            "-map", "0:a?",           # audio (if any)
            "-c:v", "libx264", "-crf", "20", "-preset", "fast",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            dst_path,
        ]
        # blur-pad: use the overlay output as video
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(ss), "-i", src_path, "-t", str(t),
            "-filter_complex", blur_pad_filter(),
            "-map", "0:a?",
            "-c:v", "libx264", "-crf", "20", "-preset", "fast",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            dst_path,
        ]
        # need to map the overlay output explicitly
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(ss), "-i", src_path, "-t", str(t),
            "-filter_complex",
            "[0:v]split=2[fg][bg];"
            "[bg]scale=1920:1080,gblur=sigma=30[blurred];"
            "[fg]scale=-1:1080[scaled];"
            "[blurred][scaled]overlay=(W-w)/2:(H-h)/2[out]",
            "-map", "[out]",
            "-map", "0:a?",
            "-c:v", "libx264", "-crf", "20", "-preset", "fast",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            dst_path,
        ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(ss), "-i", src_path, "-t", str(t),
            "-vf", simple_filter(),
            "-c:v", "libx264", "-crf", "20", "-preset", "fast",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            dst_path,
        ]

    r = subprocess.run(cmd, capture_output=True, timeout=120)
    if r.returncode != 0:
        print(f"  FAILED: {os.path.basename(dst_path)}", flush=True)
        print(r.stderr.decode(errors="replace")[-400:], flush=True)
        return False

    dur = _probe_dur(dst_path)
    over = " *** OVER 8s! ***" if dur and dur > 8.05 else ""
    print(f"  OK  {os.path.basename(dst_path):30s} {dur:.2f}s{over}", flush=True)
    return True


def _probe_dur(path):
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json",
             "-show_streams", path],
            capture_output=True, timeout=15
        )
        data = json.loads(r.stdout)
        for s in data.get("streams", []):
            if s.get("codec_type") == "video":
                return float(s.get("duration", 0))
    except Exception:
        pass
    return None


# ── main ──────────────────────────────────────────────────────────────────────

results = {}
for src_name, ss, t, dst_name, blur in CUTS:
    src = os.path.join(SRC, src_name)
    dst = os.path.join(DST, dst_name)
    print(f"\n{src_name}  [{ss:.1f}s+{t:.1f}s]  →  {dst_name}", flush=True)
    ok = run_cut(src, ss, t, dst, blur)
    results[dst_name] = "ok" if ok else "fail"

print("\n────────────────────────────────────────")
print("V3 clip summary:")
for name, status in results.items():
    print(f"  {status.upper():4s}  {name}")

fails = [k for k, v in results.items() if v == "fail"]
if fails:
    print(f"\n{len(fails)} clip(s) FAILED — check above")
    sys.exit(1)
else:
    print(f"\nAll {len(results)} clips OK")
