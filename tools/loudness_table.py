"""Loudness table for the review package: per scene VO, music bed and mix levels -> public/data/loudness_table.md"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = json.load(open(os.path.join(ROOT, "public/data/vo_words.json"), encoding="utf-8"))
M = json.load(open(os.path.join(ROOT, "public/data/music.json"), encoding="utf-8"))
MIX = os.path.join(ROOT, "out/allison-mack/preview_mix.wav")
STEM = os.path.join(ROOT, "out/allison-mack/music_stem.wav")
LIM = "alimiter=limit=0.8414:attack=5:release=50:level=false"   # -1.5 dBFS ceiling, used in the final encode


def meas(path, a=None, b=None, extra=""):
    af = (f"atrim={a}:{b}," if a is not None else "") + (extra + "," if extra else "") + "ebur128=peak=true"
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", af, "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace").stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", o)[-1]) if re.findall(r"I:\s+(-?[\d.]+) LUFS", o) else float("-inf")
    tp = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", o)
    return i, (float(tp[-1]) if tp else float("nan"))


vo = {}
for line in open(os.path.join(ROOT, "public/data/vo_loudness.md"), encoding="utf-8"):
    m = re.match(r"\|\s*(scene_\d\d)\s*\|\s*([\d.]+)\s*\|[^|]*\|[^|]*\|\s*(-?[\d.]+)\s*\|\s*(-?[\d.]+)", line)
    if m:
        vo[m.group(1)] = (float(m.group(3)), float(m.group(4)))
music_of = {}
for s in V["scenes"]:
    a, b = s["start"], s["start"] + s["duration"]
    music_of[s["scene"]] = ", ".join(dict.fromkeys(t["title"] for t in M["tracks"] if t["start"] < b and t["end"] > a))
L = ["# Loudness table (Allison Mack)", "",
     "VO = normalized scene WAV (public/audio/vo48). Music bed = music-only stem over the scene. "
     "Mix = VO + music (preview_mix.wav), before the final limiter.", "",
     "| scene | VO LUFS | VO true peak | music | music bed LUFS | bed below VO | mix LUFS | mix true peak |",
     "|---|---|---|---|---|---|---|---|"]
for s in V["scenes"]:
    a, b = s["start"], s["start"] + s["duration"]
    mi, _ = meas(STEM, a, b)
    xi, xp = meas(MIX, a, b)
    vi, vp = vo[s["scene"]]
    L.append(f"| {s['scene']} | {vi:.1f} | {vp:.1f} dBTP | {music_of[s['scene']]} | {mi:.1f} | {vi - mi:.1f} dB | {xi:.1f} | {xp:.1f} dBTP |")
ti, tp = meas(MIX)
li, lp = meas(MIX, extra=LIM)
L += ["", f"**Whole mix:** {ti:.1f} LUFS, true peak {tp:.1f} dBTP before the limiter; "
          f"**{li:.1f} LUFS, {lp:.1f} dBTP after** `{LIM}` (goes into the single final FFmpeg encode, audio only)."]
open(os.path.join(ROOT, "public/data/loudness_table.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
