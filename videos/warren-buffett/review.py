"""Approval package: out/warren-buffett/approval-01..06.jpg (per-section contact sheets), approval-clips.jpg (🔊 bites),
slot_review.html, money-stills.jpg (every money graphic, settled frame). Frames come from the real composition (stills.mjs)."""
import json, os, subprocess, textwrap, html
from PIL import Image, ImageDraw, ImageFont
O = "out/warren-buffett"; R = f"{O}/review/frames"; os.makedirs(R, exist_ok=True)
M = json.load(open(f"{O}/slot_map.json", encoding="utf-8")); SL = M["slots"]
try: F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15); FB = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 17); FBIG = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30)
except Exception: F = FB = FBIG = ImageFont.load_default()
TW, TH = 384, 216
MONEY = ("$", "%", "split", "equation", "erase", "range", "stepup", "gates47", "countdown", "big157", "verdict", "sharetable", "counter", "books", "four", "fcards", "doc=")
for s in SL:
    f0, f1 = s["f0"], max(s["f0"] + 1, s["f1"] - 1)
    settled = max(f0, f1 - 14)                                   # after every entry, before the 10-frame exits
    if s.get("bite"): s["frames"] = [round(f0 + (f1 - f0) * k) for k in (0.2, 0.5)] + [settled]
    else: s["frames"] = [round(f0 + (f1 - f0) * 0.12), settled]
    s["money"] = any(m in s["asset"] for m in MONEY) or any(o.startswith(("stat:", "prices")) for o in s["ov"])
need = sorted({f for s in SL for f in s["frames"]})
json.dump(need, open(f"{O}/review/frames.json", "w"))
r = subprocess.run(["node", "videos/warren-buffett/stills.mjs", R, f"{O}/review/frames.json", "0.25"], capture_output=True, text=True)
print(r.stdout[-300:], r.stderr[-1500:])
def fr(f): return Image.open(f"{R}/f_{f:05d}.jpg").convert("RGB").resize((TW, TH))
def ts(x): return f"{int(x//60)}:{x%60:05.2f}"
COL = {2: (60, 170, 90), 1: (220, 160, 40), 0: (210, 60, 60)}
def tile(s):
    im = Image.new("RGB", (TW, TH + 150), (14, 14, 18)); d = ImageDraw.Draw(im); im.paste(fr(s["frames"][-1]), (0, 0))
    if s.get("bite"): d.rectangle([0, 0, 130, 26], fill=(180, 30, 30)); d.text((6, 3), "SOUND BITE", font=FB, fill=(255, 255, 255))
    d.rectangle([0, TH, TW, TH + 6], fill=COL.get(s["score"], (90, 90, 90)))
    d.text((8, TH + 10), f"{ts(s['start'])}  {s['dur']:.1f}s  {s['anchor']}{' cont.' if s.get('cont') else ''}  [{s['score']}]", font=FB, fill=(255, 255, 255))
    d.text((8, TH + 32), s["asset"][:46], font=F, fill=(150, 200, 255))
    for i, ln in enumerate(textwrap.wrap(s["text"] or s["see"], 44)[:4]): d.text((8, TH + 54 + i * 20), ln, font=F, fill=(225, 225, 225) if s["text"] else (180, 180, 140))
    return im
NAMES = {1: "HOOK", 2: "THE PROMISE", 3: "THE PLAN", 4: "THE TAX", 5: "THE GATES BREAK", 6: "CLOSE"}
COLS = 6
for sc in range(1, 7):
    ss = [s for s in SL if s["scene"] == sc]; tiles = [tile(s) for s in ss]; rows = (len(tiles) + COLS - 1) // COLS
    sh = Image.new("RGB", (COLS * (TW + 8) + 8, rows * (TH + 158) + 70), (8, 8, 10)); d = ImageDraw.Draw(sh)
    d.text((12, 14), f"{sc:02d} {NAMES[sc]}  ·  {ts(ss[0]['start'])} – {ts(ss[-1]['end'])}  ·  {len(ss)} slots", font=FBIG, fill=(255, 255, 255))
    for i, t in enumerate(tiles): sh.paste(t, (8 + (i % COLS) * (TW + 8), 62 + (i // COLS) * (TH + 158)))
    sh.save(f"{O}/approval-{sc:02d}.jpg", quality=84)
bs = [s for s in SL if s.get("bite")]
sh = Image.new("RGB", (3 * (TW + 8) + 600, len(bs) * (TH + 12) + 60), (8, 8, 10)); d = ImageDraw.Draw(sh)
d.text((12, 12), f"SOUND BITES (VO paused, -16 LUFS, music 8%)  ·  {len(bs)} bites  ·  {sum(s['bite']['dur'] for s in bs):.1f}s", font=FBIG, fill=(255, 255, 255))
for r_, s in enumerate(bs):
    y = 56 + r_ * (TH + 12)
    for j, f in enumerate(s["frames"][:3]): sh.paste(fr(f), (8 + j * (TW + 8), y))
    x = 3 * (TW + 8) + 16; b = s["bite"]
    d.text((x, y), f"{b['key']}  ·  {ts(s['start'])}", font=FB, fill=(240, 200, 90)); d.text((x, y + 24), f"{b['vid']}  {b['a']:.2f}–{b['b']:.2f}s  ({b['dur']:.2f}s)", font=F, fill=(150, 200, 255))
    for i, ln in enumerate(textwrap.wrap(s["see"], 64)[:7]): d.text((x, y + 50 + i * 20), ln, font=F, fill=(230, 230, 230))
sh.save(f"{O}/approval-clips.jpg", quality=84)
ms = [s for s in SL if s["money"]]; C = 5; rows = (len(ms) + C - 1) // C
sh = Image.new("RGB", (C * (TW + 8) + 8, rows * (TH + 48) + 60), (8, 8, 10)); d = ImageDraw.Draw(sh)
d.text((12, 12), f"MONEY GRAPHICS (settled frame)  ·  {len(ms)}  ·  check every figure against C5", font=FBIG, fill=(255, 255, 255))
for i, s in enumerate(ms):
    x, y = 8 + (i % C) * (TW + 8), 56 + (i // C) * (TH + 48); sh.paste(fr(s["frames"][-1]), (x, y))
    d.text((x + 4, y + TH + 4), f"{s['anchor']}  {ts(s['start'])}", font=FB, fill=(240, 200, 90)); d.text((x + 4, y + TH + 24), (s["asset"] + " " + " ".join(s["ov"]))[:52], font=F, fill=(200, 200, 200))
sh.save(f"{O}/money-stills.jpg", quality=86)
H = ["<!doctype html><meta charset=utf-8><title>Warren Buffett: slot review</title><style>body{font:14px system-ui;background:#111;color:#ddd;margin:20px}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #333;padding:6px;vertical-align:top;text-align:left}img{width:256px;margin:0 4px 4px 0}.bite{background:#2a1414}.fixed{background:#16202a}.s2{color:#6c6}.s1{color:#db4}.s0{color:#e55}code{color:#8bf}</style>",
     f"<h1>Warren Buffett: slot review</h1><p>{html.escape(json.dumps(M['stats']))}</p><h2>Auto-flags</h2><ul>" + "".join(f"<li>{html.escape(f)}</li>" for f in (M["flags"] or ["none"])) + "</ul>"]
sc = None
for s in SL:
    if s["scene"] != sc:
        sc = s["scene"]; H.append(f"</table><h2>{sc:02d} {NAMES[sc]}</h2><table><tr><th>time</th><th>picture (real render)</th><th>slot</th><th>VO</th></tr>")
    cls = "bite" if s.get("bite") else ("fixed" if s.get("fixed") else "")
    pics = "".join(f"<img src='review/frames/f_{f:05d}.jpg'>" for f in s["frames"])
    H.append(f"<tr class='{cls}'><td>{ts(s['start'])}<br>{s['dur']:.2f}s<br>f{s['f0']}–{s['f1']}</td><td>{pics}</td><td><b>{html.escape(s['anchor'])}</b>{' (cont.)' if s.get('cont') else ''} <span class='s{s['score']}'>score {s['score']}</span><br><code>{html.escape(s['asset'])}</code><br>{html.escape(s['see'])}<br><i>{html.escape(s['note'])}</i><br>{html.escape(' · '.join(s['ov']))}</td><td>{html.escape(s['text'])}</td></tr>")
H.append("</table>")
open(f"{O}/slot_review.html", "w", encoding="utf-8").write("\n".join(H)); print("ok", len(SL), "slots,", len(ms), "money graphics")
