"""B8 automatic QC on a rendered file.
Usage: python v4/qc.py VIDEO PROPS_JSON OUT_DIR   -> writes OUT_DIR/qc.json and OUT_DIR/render_qc.html"""
import json, os, re, subprocess, sys, html
V, PROPS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
FPS = 30
def run(args): return subprocess.run(args, capture_output=True, text=True)
# 1) freezedetect: every freeze segment >= 0.7s
r = run(["ffmpeg", "-i", V, "-vf", "freezedetect=n=-60dB:d=0.7", "-an", "-f", "null", "-"]).stderr
starts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", r)]
ends = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", r)]
durs = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", r)]
freezes = [{"start": s, "end": (ends[i] if i < len(ends) else None), "dur": (durs[i] if i < len(durs) else None)} for i, s in enumerate(starts)]
# 2) mpdecimate: duplicate/dropped frames, bursts >= 10
r = run(["ffmpeg", "-i", V, "-vf", "mpdecimate=hi=768:lo=320:frac=0.33,showinfo", "-an", "-f", "null", "-"]).stderr
kept = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r)]
pr = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,pix_fmt,r_frame_rate,avg_frame_rate,width,height,nb_frames,duration,codec_type", "-of", "json", V])
streams = json.loads(pr.stdout)["streams"]
vs = next(s for s in streams if s["codec_type"] == "video"); au = next((s for s in streams if s["codec_type"] == "audio"), None)
nb = int(vs.get("nb_frames") or 0) or int(round(float(vs["duration"]) * FPS))
dropped = max(0, nb - len(kept))
bursts = []
for a, b in zip(kept, kept[1:]):
    n = round((b - a) * FPS) - 1
    if n >= 10: bursts.append({"at": a, "dup_frames": n})
# 3) ffprobe fps + duration match
vd = float(vs["duration"]); ad = float(au["duration"]) if au and au.get("duration") else None
checks = {"codec": vs["codec_name"], "pix_fmt": vs["pix_fmt"], "size": f'{vs["width"]}x{vs["height"]}', "r_frame_rate": vs["r_frame_rate"], "avg_frame_rate": vs["avg_frame_rate"],
          "video_dur": vd, "audio_dur": ad, "dur_diff": (abs(vd - ad) if ad else None), "audio_codec": au and au["codec_name"]}
unintended = [f for f in freezes if (f["dur"] or 0) >= 0.7]
passed = not unintended and not bursts and vs["avg_frame_rate"] == "30/1" and (checks["dur_diff"] is None or checks["dur_diff"] <= 0.1)
qc = {"freezes": freezes, "unintended_freezes": len(unintended), "frames": nb, "kept_by_mpdecimate": len(kept), "dropped_or_dup": dropped,
      "dropped_pct": round(100 * dropped / max(1, nb), 2), "dup_bursts_ge10": bursts, "checks": checks, "pass": passed}
json.dump(qc, open(f"{OUT}/qc.json", "w"), indent=1)
# 4) one frame at each slot start next to narration
props = json.load(open(PROPS)); rows = []
for s in props["slots"]:
    t = (s["startF"] + 3) / FPS
    fn = f"slot_{s['id'].replace('+', '_')}.jpg"
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", V, "-frames:v", "1", "-vf", "scale=480:-1", f"{OUT}/{fn}"])
    rows.append(f'<tr><td>{html.escape(s["id"])}</td><td>{s["startF"]/FPS:.2f}s<br><small>{s["durF"]}f</small></td><td>{html.escape(s["text"])}</td><td>{s["type"]}</td><td><img src="{fn}"></td></tr>')
css = "body{background:#111;color:#ddd;font:14px system-ui;margin:16px}td,th{border-bottom:1px solid #333;padding:6px;vertical-align:top}img{width:480px}small{color:#999}.ok{color:#6c6}.bad{color:#f66}"
summ = (f'<h1>Render QC</h1><p class="{"ok" if passed else "bad"}"><b>{"PASS" if passed else "FAIL"}</b> | {vs["codec_name"]} {vs["pix_fmt"]} {checks["size"]} avg {vs["avg_frame_rate"]} | video {vd:.2f}s audio {ad if ad is None else round(ad,2)}s | '
        f'freezes &gt;=0.7s: {len(unintended)} | dup/dropped frames {dropped}/{nb} ({qc["dropped_pct"]}%) | bursts of 10+: {len(bursts)}</p>')
open(f"{OUT}/render_qc.html", "w", encoding="utf-8").write(f"<!doctype html><meta charset=utf-8><style>{css}</style>{summ}<table><tr><th>slot</th><th>start</th><th>narration</th><th>type</th><th>frame at slot start (+3f)</th></tr>{''.join(rows)}</table>")
print(json.dumps(qc, indent=1))
