"""QC a Trump Plaza render. Usage: python tp/qc.py VIDEO OUT_DIR [limitSec]
freezedetect (n=-60dB:d=0.7) list, mpdecimate duplicate-frame %, ffprobe fps/codec/duration match, EBU R128 loudness,
plus one frame at every slot start (+3f) next to its narration -> OUT_DIR/qc_report.txt, qc.json, qc.html"""
import json, os, re, subprocess, sys, html
V, OUT = sys.argv[1], sys.argv[2]; LIM = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
os.makedirs(OUT, exist_ok=True); FPS = 30
def run(a): return subprocess.run(a, capture_output=True, text=True)
props = json.load(open("renders/trump-plaza.json"))
r = run(["ffmpeg", "-i", V, "-vf", "freezedetect=n=-60dB:d=0.7", "-an", "-f", "null", "-"]).stderr
st = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", r)]; en = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", r)]
freezes = [(a, en[i] if i < len(en) else None) for i, a in enumerate(st)]
# intended stillness: the 1s black before "I'm Amuse", the 04 snap to black, card holds
blacks = [(s["startF"] / FPS, (s["startF"] + s["durF"]) / FPS) for s in props["slots"] if s["type"] == "black" or s.get("kind") in ("black", "snap_black")]
def intended(a, b): return any(a >= x0 - 0.05 and (b or a) <= x1 + 0.05 for x0, x1 in blacks)
unintended = [f for f in freezes if not intended(*f)]
r = run(["ffmpeg", "-i", V, "-vf", "mpdecimate=hi=768:lo=320:frac=0.33,showinfo", "-an", "-f", "null", "-"]).stderr
kept = len(re.findall(r"pts_time:", r))
j = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,pix_fmt,avg_frame_rate,r_frame_rate,width,height,nb_frames,duration,sample_rate", "-of", "json", V]).stdout)["streams"]
vs = next(x for x in j if x["codec_type"] == "video"); au = next((x for x in j if x["codec_type"] == "audio"), None)
nb = int(vs.get("nb_frames") or 0); vd = float(vs["duration"]); ad = float(au["duration"]) if au else None
dup = max(0, nb - kept); dup_pct = round(100 * dup / max(1, nb), 2)
lo = run(["ffmpeg", "-i", V, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", lo); TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", lo)
ok = (not unintended) and vs["avg_frame_rate"] == "30/1" and vs["codec_name"] == "h264" and vs["pix_fmt"] == "yuv420p" and (ad is None or abs(vd - ad) <= 0.1)
lines = [f"QC {os.path.basename(V)}: {'PASS' if ok else 'FAIL'}",
         f"video: {vs['codec_name']} {vs['pix_fmt']} {vs['width']}x{vs['height']} avg_frame_rate {vs['avg_frame_rate']} frames {nb} duration {vd:.3f}s",
         f"audio: {au and au['codec_name']} {au and au.get('sample_rate')}Hz duration {ad}s | video-audio diff {abs(vd - ad) if ad else 'n/a'}s (limit 0.1)",
         f"loudness: integrated {I[-1] if I else '?'} LUFS, true peak {TP[-1] if TP else '?'} dBFS",
         f"freezedetect (n=-60dB:d=0.7): {len(freezes)} segment(s), unintended {len(unintended)}"] + [f"  freeze {a:.2f}-{b if b is None else round(b, 2)}s {'(intended black)' if intended(a, b) else 'UNINTENDED'}" for a, b in freezes] + [
         f"mpdecimate duplicate/near-identical frames: {dup}/{nb} = {dup_pct}% (slow Ken Burns and graphic holds count here)"]
open(f"{OUT}/qc_report.txt", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
json.dump(dict(pass_=ok, freezes=freezes, unintended=unintended, dup_pct=dup_pct, lufs=I[-1] if I else None), open(f"{OUT}/qc.json", "w"), indent=1)
rows = []
for s in props["slots"]:
    t = (s["startF"] + 3) / FPS
    if t > min(LIM, vd): continue
    fn = f"slot_{s['id']}_{s['startF']}.jpg"
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", V, "-frames:v", "1", "-vf", "scale=480:-1", f"{OUT}/{fn}"])
    mid = f"mid_{s['id']}_{s['startF']}.jpg"; run(["ffmpeg", "-y", "-v", "error", "-ss", f"{(s['startF'] + s['durF'] / 2) / FPS:.3f}", "-i", V, "-frames:v", "1", "-vf", "scale=480:-1", f"{OUT}/{mid}"])
    rows.append(f"<tr><td>{s['id']}<br><small>{s['type']} {s.get('kind', '')}</small></td><td>{s['startF'] / FPS:.2f}s<br><small>{s['durF']}f</small></td><td>{html.escape(s.get('text') or s.get('title') or '')}</td><td><img src='{fn}'></td><td><img src='{mid}'></td></tr>")
css = "body{background:#111;color:#ddd;font:14px system-ui;margin:16px}td{border-bottom:1px solid #333;padding:6px;vertical-align:top}img{width:420px}small{color:#999}pre{color:#fc3}"
open(f"{OUT}/qc.html", "w", encoding="utf-8").write(f"<!doctype html><meta charset=utf-8><style>{css}</style><pre>{html.escape(chr(10).join(lines))}</pre><table><tr><th>slot</th><th>start</th><th>narration</th><th>+3f</th><th>mid</th></tr>{''.join(rows)}</table>")

if not ok:
    sys.exit(1)
