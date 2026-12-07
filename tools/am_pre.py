"""Pre-render the heavy pieces (B7) one at a time: ACT cards, DOS pyramid x3, sentence chart x5.
Each job from renders/allison-mack.json "pre" -> Remotion (AmPre) -> ffmpeg B2 settings -> public/clips/am_pre_<name>.mp4.
A job is re-rendered only when its props changed (hash in out/allison-mack/pre_hash.json).
Usage: python tools/am_pre.py [name ...]"""
import hashlib, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(ROOT, "renders", "allison-mack.json"), encoding="utf-8"))
HJ = os.path.join(ROOT, "out", "allison-mack", "pre_hash.json")
H = json.load(open(HJ)) if os.path.exists(HJ) else {}
SRC = [os.path.join(ROOT, "src", "am", f) for f in ("Pre.jsx", "kit.jsx")]
code = hashlib.md5(b"".join(open(f, "rb").read() for f in SRC)).hexdigest()
B2 = ["-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-r", "30", "-g", "30", "-keyint_min", "30",
      "-sc_threshold", "0", "-movflags", "+faststart", "-an"]
only = sys.argv[1:]
tmp = os.path.join(ROOT, "tmp", "am_pre"); os.makedirs(tmp, exist_ok=True)
for j in P["pre"]:
    if only and j["name"] not in only:
        continue
    h = hashlib.md5((json.dumps(j, sort_keys=True) + code).encode()).hexdigest()
    out = os.path.join(ROOT, j["out"])
    if H.get(j["name"]) == h and os.path.exists(out):
        continue
    pj = os.path.join(tmp, f"{j['name']}.json"); json.dump(j, open(pj, "w"))
    raw = os.path.join(tmp, f"{j['name']}.mp4")
    print(f"[{j['name']}] {j['piece']} {j['durF']} f", flush=True)
    subprocess.run(["npx", "remotion", "render", "src/am/index.js", "AmPre", raw, f"--props={pj}", "--codec=h264", "--crf=14",
                    "--pixel-format=yuv420p", "--concurrency=4", "--log=error"], cwd=ROOT, check=True, shell=(os.name == "nt"))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, *B2, out], check=True)
    n = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames",
                        "-of", "default=nw=1:nk=1", out], capture_output=True, text=True).stdout.strip()
    print(f"  -> {j['out']} ({n} frames, want {j['durF']})", flush=True)
    os.remove(raw)
    H[j["name"]] = h; json.dump(H, open(HJ, "w"), indent=1)
print("pre-render done")
