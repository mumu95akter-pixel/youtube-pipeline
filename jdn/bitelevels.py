"""Measure each 🔊 bite window (ebur128) -> gain to -17 LUFS (1 dB under the VO). out/jaden-smith/bite_levels.json"""
import json, re, subprocess
S = open("jdn/.scratch").read().strip(); vo = json.load(open("public/data/vo_words.json", encoding="utf-8")); out = {}
for x in vo["inserts"]:
    if not x["label"].startswith("bite:"): continue
    vid, rest = x["label"][5:].split("@"); i, d = map(float, rest.split(":"))
    r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(i), "-t", str(d), "-i", f"{S}/yt/{vid}.mp4", "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); P = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
    g = min(-17 - I, -1.0 - P, 12.0)   # never more than +12 dB (the Pursuit moment is near-silent room tone; keep it quiet)
    out[x["label"]] = dict(raw_lufs=I, peak=P, gain_db=round(g, 1), out_lufs=round(I + g, 1)); print(x["label"], out[x["label"]])
json.dump(out, open("out/jaden-smith/bite_levels.json", "w"), indent=1)
