"""Download the chosen stock/photo candidate for every S/P asset, ONE at a time (foreground).
Picks were made by looking at the candidate sheets (out/allison-mack/cands/review/*.jpg).
S -> public/stock/<uid>.mp4  (B2 transcode, muted, 0.5 s in, slot length + 1 s)
P -> public/photos/<uid>.jpg (longest side capped at 2400 px)
Writes public/data/picks.json (source page, credit, licence, file) for the ledger and credits.
Usage: python tools/media_fetch.py [max_items]
"""
import io
import json
import os
import subprocess
import sys
import urllib.request

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, "out", "allison-mack", "cands", "cands.json"), encoding="utf-8"))
OUTJ = os.path.join(ROOT, "public", "data", "picks.json")
TMP = os.path.join(ROOT, "tmp", "dl")
UA = {"User-Agent": "Mozilla/5.0"}
B2 = ["-vf", "fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
      "setsar=1,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-r", "30", "-g", "30", "-keyint_min", "30",
      "-sc_threshold", "0", "-movflags", "+faststart", "-an"]

# uid -> (candidate index, score after pick, note)
PICKS = {
    "01-25.1": (1, 1, "camera under a hard light"),
    "02-02.1": (0, 1, "baroque opera house interior (not the actual German house)"),
    "02-03.1": (3, 2, "Long Beach harbour aerial (Pexels title confirms Long Beach)"),
    "02-04.1": (0, 1, "hands turning a magazine; cand 2 rejected (Playboy, S3)"),
    "02-05.1": (1, 2, "Hollywood sign aerial (whole slot; clapperboard dropped to keep abstract footage under 10%)"),
    "02-06.1": (1, 1, "empty room of chairs"),
    "02-07.1": (0, 2, "single chair under a spotlight"),
    "02-08.1": (0, 1, "theatre audience from behind, no faces"),
    "02-09.1": (0, 2, "official The Hidden Third cover art (Apple Podcasts)"),
    "02-10.1": (0, 2, "TV studio floor, crew in silhouette"),
    "02-12.1": (0, 1, "empty office corridor"),
    "02-13.1": (0, 2, "production trailers parked on a lot"),
    "02-15.1": (3, 1, "rows of empty red seats"),
    "03-03.1": (3, 1, "stacks of old magazines/comics"),
    "03-06.1": (4, 2, "newspapers on a desk, no people"),
    "03-07.1": (4, 1, "hands typing on a typewriter"),
    "03-11.1": (4, 2, "newspaper spread on a desk"),
    "03-12.1": (0, 1, "printing press stacking papers"),
    "03-14.1": (1, 2, "New York Times building with its logo (Commons CC BY-SA 4.0)"),
    "04-06.1": (4, 2, "Black Rock Forest, Hudson Valley NY (upstate New York)"),
    "04-07.1": (4, 1, "lodge in pine woods, daylight"),
    "05-02.1": (5, 2, "Albany aerial with the Hudson (Commons CC BY 4.0, requery)"),
    "05-09.2": (2, 1, "hands tying a belt, no face"),
    "05-14.1": (2, 1, "hands typing on a phone"),
    "05-15.1": (1, 2, "screenshot of Mack's @EmWatson tweet (blur the retweeter avatars)"),
    "07-26.1": (1, 1, "dark empty corridor"),
    "07-27.1": (0, 1, "lone lit house at night"),
    "07-28.1": (2, 1, "shattered glass"),
    "08-01.1": (3, 1, "street of houses at night, no people (requery; old pick showed two women in a lit window = re-enactment, S3/S5)"),
    "08-06.1": (1, 1, "lit windows of a dark building, no people (old pick had a figure behind a barred window)"),
    "08-12.1": (1, 1, "rain on a dark window"),
    "08-16.1": (2, 1, "hands packing a suitcase"),
    "08-17.1": (0, 2, "Corning Tower, Empire State Plaza, Albany (Commons CC BY-SA 4.0)"),
    "08-20.1": (3, 1, "hand writing in a notebook"),
    "09-08.1": (2, 2, "Puerto Vallarta aerial (Pexels title confirms)"),
    "09-17.1": (3, 1, "California residential street"),
    "11-22.1": (0, 2, "FCI Dublin entrance sign (Commons CC BY-SA 4.0)"),
    "11-22.2": (1, 2, "FCI Dublin aerial, front of the prison (Commons CC BY-SA 4.0); splits the 4.1 s still (B3)"),
    "12-16.1": (0, 1, "empty stone staircase, slow push (requery, no people)"),
    "13-02.1": (0, 2, "USP Tucson (Commons, public domain)"),
    "13-06.1": (1, 2, "US Supreme Court building"),
    "13-09.1": (2, 2, "Sarah Edmondson, recent interview frame (requery; date unverified)"),
    "13-10.1": (2, 1, "podcast microphone, no people"),
    "13-13.1": (4, 2, "Frank Meeink interview portrait; tattoo/symbol candidates rejected (S3)"),
    "13-14.1": (0, 2, "Frank Meeink, documentary interview frame with his name strap; second Meeink still so neither runs past 3-4 s (B3)"),
    "13-16.1": (2, 1, "empty library aisle (requery; old pick showed students = S5 stand-in risk)"),
    "13-21.1": (1, 1, "newspaper press run (different Pexels video from 03-12)"),
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(r.stderr[-800:])
    return r.stdout


def fetch(url, path):
    for a in range(3):
        try:
            return _fetch(url, path)
        except Exception as e:  # noqa: BLE001
            print("  retry", a + 1, e, flush=True)
            if os.path.exists(path):
                os.remove(path)
    raise RuntimeError("download failed 3x")


def _fetch(url, path):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, open(path, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)


def main():
    lim = int(sys.argv[1]) if len(sys.argv) > 1 else 999
    os.makedirs(TMP, exist_ok=True)
    for d in ("stock", "photos"):
        os.makedirs(os.path.join(ROOT, "public", d), exist_ok=True)
    out = json.load(open(OUTJ, encoding="utf-8")) if os.path.exists(OUTJ) else {}
    used = {}
    for uid, (i, score, note) in PICKS.items():
        c = C[uid]["cands"][i]
        k = (c["src"], c.get("id") or c.get("full"))
        if k in used:
            raise SystemExit(f"duplicate pick {uid} = {used[k]}")
        used[k] = uid
    n = 0
    for uid, (i, score, note) in PICKS.items():
        if uid in out and os.path.exists(os.path.join(ROOT, out[uid]["file"])):
            continue
        if n >= lim:
            break
        n += 1
        m = C[uid]
        c = m["cands"][i]
        print(f"[{uid}] {m['kind']} cand {i}: {note}", flush=True)
        if m["kind"] == "S":
            raw = os.path.join(TMP, f"{uid}.src.mp4")
            fetch(c["file"], raw)
            rel = f"public/stock/{uid}.mp4"
            length = min(m["dur"] + 1.0, c["dur"] - 0.6)
            run(["ffmpeg", "-y", "-v", "error", "-ss", "0.5", "-i", raw, "-t", f"{length:.3f}", *B2,
                 os.path.join(ROOT, rel)])
            os.remove(raw)
            pr = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                 "stream=codec_name,pix_fmt,r_frame_rate,width,height:format=duration", "-of", "json",
                                 os.path.join(ROOT, rel)]))
            s = pr["streams"][0]
            ok = (s["codec_name"], s["pix_fmt"], s["r_frame_rate"], s["width"], s["height"]) == ("h264", "yuv420p", "30/1", 1920, 1080)
            rec = {"kind": "S", "file": rel, "src": c["src"], "id": c["id"], "page": c["page"], "credit": c["credit"],
                   "credit_url": c["credit_url"], "licence": "Pexels License" if c["src"] == "pexels" else "Pixabay Content License",
                   "dur": round(float(pr["format"]["duration"]), 2), "verify": "OK" if ok else f"BAD {s}"}
        else:
            rel = f"public/photos/{uid}.jpg"
            low = False
            try:
                b = urllib.request.urlopen(urllib.request.Request(c["full"], headers=UA), timeout=60).read()
                im = Image.open(io.BytesIO(b))
                im.load()
            except Exception as e:  # noqa: BLE001
                print("  full image failed, using thumbnail:", e)
                b = urllib.request.urlopen(urllib.request.Request(c["thumb"], headers=UA), timeout=60).read()
                im = Image.open(io.BytesIO(b))
                im.load()
                low = True
            im = im.convert("RGB")
            im.thumbnail((2400, 2400), Image.LANCZOS)
            im.save(os.path.join(ROOT, rel), quality=92)
            rec = {"kind": "P", "file": rel, "src": c["src"], "page": c["page"], "title": c.get("title"),
                   "credit": c["credit"] or c["src"], "licence": c["licence"], "w": im.width, "h": im.height,
                   "verify": "LOW-RES (thumbnail)" if low or max(im.size) < 1000 else "OK"}
        rec.update({"cand": i, "query": m["query"], "score": score, "note": note})
        out[uid] = rec
        json.dump(out, open(OUTJ, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"  -> {rec['file']} {rec['verify']}", flush=True)
    left = [u for u in PICKS if u not in out]
    print(f"done; {len(left)} left")


if __name__ == "__main__":
    main()
