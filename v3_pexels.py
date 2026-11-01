"""V3 stock downloader — downloads missing k3_px_ clips from Mixkit.co.

Pexels API is Cloudflare-blocked from this IP, so we use Mixkit.co instead.
Each slot has a curated list of verified Mixkit URLs (browsed manually).
yt-dlp downloads the first URL that works, then ffmpeg trims to ≤7.5s.

Saves to public/clips/k3_px_XX_NN.mp4

Usage:
  py v3_pexels.py
"""
import os, sys, subprocess, tempfile, shutil
from pathlib import Path

OUT_DIR = "public/clips"
MAX_DUR = 7.5

# Verified Mixkit URLs (browsed 2026-11-01).
# Each entry: (output_filename, [url_candidates])
# 21 clips total = 3 per scene × 7 scenes.  Rule 5: each URL used once.
CLIPS = [
    # ── sc1 — Uganda Open: Africa / wildlife B-roll ──────────────────────────
    ("k3_px_01_01.mp4", [
        "https://mixkit.co/free-stock-video/cheetahs-near-a-water-hole-11146/",
    ]),
    ("k3_px_01_02.mp4", [
        "https://mixkit.co/free-stock-video/african-elephants-walking-on-a-dusty-ground-11077/",
    ]),
    ("k3_px_01_03.mp4", [
        "https://mixkit.co/free-stock-video/waterfall-in-the-middle-of-the-jungle-in-africa-10990/",
    ]),

    # ── sc2 — The Book: biography / African context B-roll ───────────────────
    ("k3_px_02_01.mp4", [
        "https://mixkit.co/free-stock-video/aerial-view-of-the-nile-river-in-the-countryside-9600/",
    ]),
    ("k3_px_02_02.mp4", [
        "https://mixkit.co/free-stock-video/africa-sign-4006/",
    ]),
    ("k3_px_02_03.mp4", [
        "https://mixkit.co/free-stock-video/giraffe-eating-4112/",
    ]),

    # ── sc3 — Uganda 2018: savanna / village B-roll ──────────────────────────
    ("k3_px_03_01.mp4", [
        "https://mixkit.co/free-stock-video/huge-argan-tree-in-the-savanna-4027/",
    ]),
    ("k3_px_03_02.mp4", [
        "https://mixkit.co/free-stock-video/group-of-lemurs-on-a-trunk-16035/",
    ]),
    ("k3_px_03_03.mp4", [
        "https://mixkit.co/free-stock-video/small-village-in-mali-with-traffic-heading-through-29056/",
    ]),

    # ── sc4 — Kanye / Bianca / Fashion: clothing / style B-roll ─────────────
    ("k3_px_04_01.mp4", [
        "https://mixkit.co/free-stock-video/hand-selecting-through-clothes-23327/",
    ]),
    ("k3_px_04_02.mp4", [
        "https://mixkit.co/free-stock-video/stylish-woman-leaning-in-a-camaro-44556/",
    ]),
    ("k3_px_04_03.mp4", [
        "https://mixkit.co/free-stock-video/stylish-woman-sitting-on-a-camaro-44555/",
    ]),

    # ── sc5 — Critical Reception / Met Gala: luxury / glamour B-roll ─────────
    ("k3_px_05_01.mp4", [
        "https://mixkit.co/free-stock-video/luxury-white-sports-car-in-the-highway-at-sunset-35540/",
    ]),
    ("k3_px_05_02.mp4", [
        "https://mixkit.co/free-stock-video/accelerating-car-dashboard-64/",
    ]),
    ("k3_px_05_03.mp4", [
        "https://mixkit.co/free-stock-video/a-red-sports-car-traveling-along-a-curvy-asphalt-road-52427/",
    ]),

    # ── sc6 — The Word / F1: sports car / racing B-roll ─────────────────────
    ("k3_px_06_01.mp4", [
        "https://mixkit.co/free-stock-video/red-sports-car-74/",
    ]),
    ("k3_px_06_02.mp4", [
        "https://mixkit.co/free-stock-video/close-up-of-red-sports-car-63/",
    ]),
    ("k3_px_06_03.mp4", [
        "https://mixkit.co/free-stock-video/red-sports-car-side-view-50/",
    ]),

    # ── sc7 — All's Fair / Mexico City: city / night B-roll ──────────────────
    ("k3_px_07_01.mp4", [
        "https://mixkit.co/free-stock-video/parked-red-sports-car-66/",
    ]),
    ("k3_px_07_02.mp4", [
        "https://mixkit.co/free-stock-video/closeup-of-red-sports-car-49/",
    ]),
    ("k3_px_07_03.mp4", [
        "https://mixkit.co/free-stock-video/two-avenues-with-many-cars-traveling-at-night-34562/",
    ]),
]

os.makedirs(OUT_DIR, exist_ok=True)


def probe_duration(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True
    )
    try:
        return float(r.stdout.strip())
    except Exception:
        return None


def trim_clip(src, dst, max_s=MAX_DUR):
    dur = probe_duration(src)
    if dur is None:
        return False
    if dur <= max_s + 0.05:
        shutil.copy2(src, dst)
        return True
    r = subprocess.run(
        ["ffmpeg", "-y", "-i", src, "-t", str(max_s),
         "-c:v", "libx264", "-crf", "18", "-preset", "fast",
         "-c:a", "aac", "-b:a", "128k", dst],
        capture_output=True
    )
    return r.returncode == 0 and os.path.exists(dst)


def download_mixkit(url, tmp_path):
    r = subprocess.run(
        ["yt-dlp", "-f", "best", "-o", tmp_path,
         "--no-playlist", "--quiet", url],
        capture_output=True
    )
    if r.returncode != 0:
        return False
    # yt-dlp may add an extension — find the actual output file
    if os.path.exists(tmp_path):
        return True
    parent = Path(tmp_path).parent
    stem   = Path(tmp_path).stem
    for p in parent.iterdir():
        if p.stem == stem and p.suffix.lower() in (".mp4", ".webm", ".mov"):
            os.rename(str(p), tmp_path)
            return True
    return False


already_done = 0
downloaded   = 0
failed       = []

for fname, urls in CLIPS:
    out_path = os.path.join(OUT_DIR, fname)
    if os.path.exists(out_path):
        print(f"  SKIP (exists): {fname}")
        already_done += 1
        continue

    ok = False
    for url in urls:
        slug = url.rstrip("/").split("/")[-1]
        print(f"  Trying {slug} → {fname} …", flush=True)
        with tempfile.TemporaryDirectory() as tmp_dir:
            raw = os.path.join(tmp_dir, "raw.mp4")
            if not download_mixkit(url, raw):
                print(f"    yt-dlp failed", flush=True)
                continue
            dur = probe_duration(raw)
            print(f"    downloaded  dur={dur:.1f}s", flush=True)
            if trim_clip(raw, out_path):
                final_dur = probe_duration(out_path)
                print(f"    SAVED  {fname}  ({final_dur:.1f}s)", flush=True)
                ok = True
                break
            else:
                print(f"    trim failed", flush=True)

    if ok:
        downloaded += 1
    else:
        print(f"  FAIL: {fname} — all URLs exhausted")
        failed.append(fname)

print(f"\nDone: {already_done} skipped, {downloaded} downloaded, {len(failed)} failed")
if failed:
    print("FAILED clips:")
    for f in failed:
        print(f"  {f}")
    sys.exit(1)
