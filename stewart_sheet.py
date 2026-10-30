"""Approval contact sheets for the Stewart tribute -> out/stewart/approval-*.jpg

  page 1  : the three kinds of clip you asked to confirm
            (a) the 5 flagged clips: chosen frame + start-end
            (b) one mid-frame from every verified clip in the plan
  page 2+ : the edit scene by scene, one thumbnail per cut with its time range
"""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont

TW, TH = 440, 248
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
OUT = "out/stewart"
props = json.load(open("renders/stewart.json"))
clips = {c["file"]: c for c in json.load(open(f"{OUT}/clips.json"))}
os.makedirs(f"{OUT}/sheet", exist_ok=True)


def frame(path, t, name):
    out = f"{OUT}/sheet/{name}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0):.2f}", "-i", path, "-frames:v", "1", "-vf", f"scale={TW}:{TH}:force_original_aspect_ratio=decrease", out], check=False)
    return out


def tile(path):
    bg = Image.new("RGB", (TW, TH), (18, 18, 18))
    try:
        im = Image.open(path).convert("RGB")
        im.thumbnail((TW, TH))
        bg.paste(im, ((TW - im.width) // 2, (TH - im.height) // 2))
    except Exception:
        pass
    return bg


def page(items, title, out, cols=4, note=None):
    rows = (len(items) + cols - 1) // cols
    W, H = cols * (TW + 10) + 10, rows * (TH + 58) + 70
    sh = Image.new("RGB", (W, H), (12, 12, 12))
    d = ImageDraw.Draw(sh)
    d.text((10, 10), title, font=FB, fill=(230, 184, 118))
    if note:
        d.text((10, 40), note, font=F, fill=(200, 200, 200))
    for i, (img, l1, l2) in enumerate(items):
        x, y = 10 + (i % cols) * (TW + 10), 70 + (i // cols) * (TH + 58)
        sh.paste(img, (x, y))
        d.text((x + 2, y + TH + 3), l1[:62], font=F, fill=(240, 240, 240))
        d.text((x + 2, y + TH + 24), l2[:62], font=F, fill=(160, 160, 160))
    sh.save(out, quality=80)
    print(out, len(items))


# -------- page 1a: flagged clips (frames at start / chosen middle / end of the pick)
flag = [
    ("scene_07_03", "Logan trailer (20th Century Studios)", "picked 0:53-0:57: Charles + Logan in the truck"),
    ("scene_07_04", "Doctor Strange 2 Illuminati (fan)", "picked 2:40-2:45: Xavier's hover-chair entrance"),
    ("scene_12_03", "Picard S3 finale 'Engage' (fan)", "picked 0:12-0:17: Picard says Engage at ~0:15"),
    ("scene_06_02", "Picard facepalm (fan)", "whole 7s clip"),
]
items = []
for name, l1, l2 in flag:
    c = clips[f"clips/{name}.mp4"]
    p = f"public/clips/{name}.mp4"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
    for lab, t in (("in", 0.6), ("mid", dur / 2), ("out", dur - 0.7)):
        items.append((tile(frame(p, t, f"{name}_{lab}")), f"{l1} [{lab}]", l2))
page(items, "A. Flagged clips: the frames I picked", f"{OUT}/approval-1a.jpg", cols=3,
     note="Each row = start / middle / end of the chosen window. The Marvel 'X-Men Will Return' clip (scene_10_04) is NOT used: I could not confirm it is Stewart's voice and no Stewart is on screen.")

# -------- page 1b: one mid frame per verified clip actually in the plan
used = []
for s in props["slots"]:
    if s["type"] == "video" and s.get("ref", "").startswith("scene_") and s["ref"] not in used:
        used.append(s["ref"])
verified_items = []
for ref in sorted(used):
    if ref in ("scene_07_03", "scene_07_04", "scene_12_03", "scene_06_02"):
        continue
    c = clips[f"clips/{ref}.mp4"]
    sl = next(x for x in props["slots"] if x.get("ref") == ref)
    t = (sl.get("in_ms", 500) + min(sl.get("play_ms", 4000), 8000) / 2) / 1000
    verified_items.append((tile(frame(f"public/clips/{ref}.mp4", t, f"{ref}_mid")), f"{ref}  {c['start']}-{c['end']}s  {'FAN' if c['fan'] else ''}", c["note"]))
page(verified_items, "B. Verified clips: one mid-frame each (check it shows Stewart / the right scene)", f"{OUT}/approval-1b.jpg", cols=4,
     note="scene_05_02 (ITV, 'McKellen said don't go') shows a talking head who is not Stewart, so I dropped it. 01_03, 06_03 and 07_01 are trimmed to the seconds where Stewart is on screen.")

# -------- page 2+: the edit, scene by scene
slots = props["slots"]
plan = json.load(open(f"{OUT}/plan.json"))["scenes"]
for n in range(1, 13):
    a, b = plan[str(n)]["start"], plan[str(n)]["end"]
    items = []
    for i, s in enumerate(slots):
        if s["start"] >= b or s["end"] <= a:
            continue
        if s["type"] == "black":
            im = Image.new("RGB", (TW, TH), (0, 0, 0))
            lab = "black"
        elif s["type"] == "image":
            im = tile("public/" + s["file"])
            lab = s["ref"] + (" paper" if s.get("paper") else "")
        else:
            t = (s.get("in_ms", 0) + min(s.get("play_ms", 3000), s["end"] - s["start"]) / 2) / 1000
            im = tile(frame("public/" + s["file"], t, f"slot{i}"))
            lab = s["ref"] + (" (audio bite)" if s.get("audio") else "")
        items.append((im, f"{s['start']/1000:6.1f}s  {(s['end']-s['start'])/1000:4.1f}s  {s.get('grade') or ''}", lab))
    ovs = [o for o in props["overlays"] if a <= o["start"] < b and o["kind"] not in ("caption",)]
    note = "overlays: " + ", ".join(f"{o['kind']}@{o['start']/1000:.1f}" for o in ovs)
    page(items, f"scene_{n:02d}  {a/1000:.1f}-{b/1000:.1f}s", f"{OUT}/approval-s{n:02d}.jpg", cols=5, note=note[:260])
