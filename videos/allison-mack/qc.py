"""QC for the Allison Mack render (R7). Writes warnings only, never blocks or deletes the video.
  out/qc/qc_report.txt   ::warning:: lines + measurements
  out/qc/render_qc.html  one frame per scene start (inside the rendered range)
Checks: freezedetect n=-60dB:d=0.7, mpdecimate duplicate-frame %, video vs audio duration (<= 0.1 s), avg_frame_rate 30/1, loudness.
Usage: python3 videos/allison-mack/qc.py <mp4> <outdir> <first frame> <last frame>"""
import base64, json, os, re, subprocess, sys

mp4, od, A, B = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(od, exist_ok=True)
P = json.load(open("renders/allison-mack.json", encoding="utf-8"))
B = min(B, P["totalF"] - 1)
L, W = [], []
run = lambda c: subprocess.run(c, capture_output=True, text=True)  # noqa: E731

pr = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,avg_frame_rate,duration,width,height,pix_fmt,sample_rate",
                     "-show_entries", "format=duration,size", "-of", "json", mp4]).stdout)
v = next(s for s in pr["streams"] if s["codec_type"] == "video"); a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
L.append(f"video {v['codec_name']} {v['width']}x{v['height']} {v['pix_fmt']} avg_frame_rate {v['avg_frame_rate']} duration {v['duration']} s; "
         f"audio {a and a['codec_name']} {a and a['sample_rate']} Hz duration {a and a['duration']} s; file {int(pr['format']['size']) / 1e6:.1f} MB")
if v["avg_frame_rate"] != "30/1":
    W.append(f"avg_frame_rate is {v['avg_frame_rate']}, expected 30/1")
want = (B - A + 1) / 30
if abs(float(v["duration"]) - want) > 0.1:
    W.append(f"video duration {float(v['duration']):.3f} s, expected {want:.3f} s")
if a is None:
    W.append("no audio stream")
elif abs(float(v["duration"]) - float(a["duration"])) > 0.1:
    W.append(f"video {float(v['duration']):.3f} s vs audio {float(a['duration']):.3f} s differ by more than 0.1 s")

# freezes; the CBS Raniere photo card and photo holds are expected to be still-ish, listed with the item that owns them
fz = run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-vf", "freezedetect=n=-60dB:d=0.7", "-map", "0:v", "-f", "null", "-"]).stderr
starts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", fz)]; durs = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", fz)]
def owner(t):
    f = A + int(t * 30)
    s = next((x for x in P["slots"] if x["startF"] <= f < x["startF"] + x["durF"]), None)
    return f"{s['id']} {s['type']} {s.get('kind') or s.get('file', '')}" if s else "?"
for t, d in zip(starts, durs + [0] * (len(starts) - len(durs))):
    W.append(f"freeze {d:.2f} s at {(A / 30) + t:.2f} s (frame {A + int(t * 30)}): {owner(t)}")
L.append(f"freezedetect: {len(starts)} freeze(s) >= 0.7 s")

# duplicate frames
md = run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-vf", "mpdecimate,showinfo", "-map", "0:v", "-f", "null", "-"]).stderr
kept = len(re.findall(r"\] n:\s*\d+", md)); tot = B - A + 1
dup = 100 * (1 - kept / tot) if tot else 0
L.append(f"mpdecimate: {kept}/{tot} frames differ from the previous one; duplicates {dup:.1f}%")
if dup > 40:  # slow Ken Burns pushes and settled cards read as duplicates to mpdecimate
    W.append(f"duplicate frames {dup:.1f}% (> 40%)")

lo = run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr.split("Summary:")[-1]
I = re.search(r"I:\s+(-?[\d.]+) LUFS", lo); TP = re.search(r"Peak:\s+(-?[\d.]+) dBFS", lo)
L.append(f"loudness: {I and I.group(1)} LUFS integrated, true peak {TP and TP.group(1)} dBFS")
if TP and float(TP.group(1)) > -1.0:
    W.append(f"true peak {TP.group(1)} dBFS above -1.0")

# one frame per scene start (first item of each scene) inside the range
firsts = {}
for s in P["slots"]:
    m = re.match(r"(\d\d)-", s["id"]) or re.match(r"(ACT\d)", s["id"])
    if m and m.group(1) not in firsts:
        firsts[m.group(1)] = s["startF"]
cells = []
for k, f in sorted(firsts.items(), key=lambda x: x[1]):
    if not (A <= f <= B):
        continue
    t = (f - A + 6) / 30
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", mp4, "-frames:v", "1", "-vf", "scale=640:-2", "-f", "image2pipe", "-vcodec", "mjpeg", "-"], capture_output=True).stdout
    cells.append(f"<figure><img src='data:image/jpeg;base64,{base64.b64encode(raw).decode()}'><figcaption>{'scene ' + k if k.isdigit() else k} · frame {f} · {f / 30:.2f} s</figcaption></figure>")
open(os.path.join(od, "render_qc.html"), "w", encoding="utf-8").write(
    "<!DOCTYPE html><meta charset=utf-8><title>render QC</title><style>body{background:#111;color:#ddd;font:14px sans-serif}"
    "figure{display:inline-block;margin:8px}</style>" + f"<h1>Allison Mack render QC · frames {A}-{B}</h1>" + "".join(cells))
rep = [f"QC frames {A}-{B}", *L, f"{len(W)} warning(s)"] + [f"::warning::{w}" for w in W]
open(os.path.join(od, "qc_report.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
print("\n".join(rep))
