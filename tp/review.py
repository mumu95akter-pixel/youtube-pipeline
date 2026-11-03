"""Build out/trump-plaza/ review: slot_review.html, approval-sXX.jpg, approval-clips.jpg (frames in review/f/)."""
import json, os, io, html, subprocess, textwrap, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
S = open("tp/.scratch").read().strip(); O = "out/trump-plaza"; F = f"{O}/review/f"; os.makedirs(F, exist_ok=True)
d = json.load(open(f"{O}/slot_map.json")); slots = d["slots"]; summ = d["summary"]
IMG = json.load(open(f"{O}/img_cands.json")); META = {m["id"]: m for m in json.load(open(f"{O}/clipmeta.json")) if "id" in m}
ASR = json.load(open(f"{O}/clip_asr.json"))
def font(sz):
    for f in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
F14, F18, F22, F30 = font(14), font(18), font(22), font(30)
W, H = 320, 180
def fit(im):
    im = im.convert("RGB"); r = max(W / im.width, H / im.height)
    im = im.resize((max(W, int(im.width * r + .5)), max(H, int(im.height * r + .5))))
    x, y = (im.width - W) // 2, (im.height - H) // 2; return im.crop((x, y, x + W, y + H))
def card(lines, bg=(18, 16, 14), fg=(240, 232, 220), acc=None):
    im = Image.new("RGB", (W, H), bg); dr = ImageDraw.Draw(im); y = 14
    for i, ln in enumerate(lines):
        for part in textwrap.wrap(ln, 34)[:6]:
            dr.text((12, y), part, fill=acc if (acc and i == 0) else fg, font=F18 if i else F22); y += 24 if i else 28
    return im
def img_file(key):
    k, i = key.rsplit("_", 1); return IMG[k][int(i)]
def frames(s):
    a = s["asset"]; t = a.split(":")[0]; base = f"{F}/{s['id']}"
    out = [f"{base}_{j}.jpg" for j in range(3)]
    if all(os.path.exists(p) for p in out): return out
    if t == "img":
        im = Image.open(img_file(a[4:])["file"]).convert("RGB")
        for j, sc in enumerate((1.0, 1.04, 1.08)):
            w, h = int(im.width / sc), int(im.height / sc); x, y = (im.width - w) // 2, (im.height - h) // 2
            fit(im.crop((x, y, x + w, y + h))).save(out[j], quality=82)
    elif t == "yt":
        f, ss = a[3:].split("@"); ss = float(ss); src = f"{S}/yt/{f}.mp4"
        for j, tt in enumerate((ss + 0.05, ss + s["dur"] / 2, ss + s["dur"] - 0.1)):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", src, "-frames:v", "1", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", out[j]])
    elif t == "px":
        for j, u in enumerate(s["px"]["pics"][:3]):
            try: fit(Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read()))).save(out[j], quality=82)
            except Exception: card(["(frame failed)"]).save(out[j])
    else:
        kind = a.split(":", 1)[1] if ":" in a else a
        if t == "quote": c = card(["QUOTE CARD", a[6:]], acc=(233, 180, 76))
        elif t == "black": c = card(["BLACK 1.0s"], bg=(0, 0, 0))
        elif t == "card": c = card([f"{kind.upper()}", s["see"]], acc=(233, 180, 76))
        else: c = card([f"GRAPHIC: {kind}", s["see"]], acc=(120, 190, 255))
        for p in out: c.save(p, quality=82)
    for p in out:
        if not os.path.exists(p): card(["(missing frame)"]).save(p)
    return out
with ThreadPoolExecutor(6) as ex: FR = dict(zip([s["id"] for s in slots], ex.map(frames, slots)))
def tc(t): return f"{int(t//60)}:{t%60:05.2f}"
def src_of(s):
    a = s["asset"]; t = a.split(":")[0]
    if t == "img": m = img_file(a[4:]); return f'{a[4:]} {m["w"]}x{m["h"]}<br>q: {html.escape(m["q"])}<br><a href="{html.escape(m["src"] or "")}">{html.escape((m["src"] or "")[:60])}</a>'
    if t == "yt":
        f, ss = a[3:].split("@"); vid = f[:11]; off = float(f[12:]) if len(f) > 12 else 0.0
        o = off + float(ss); m = META.get(vid, {})
        return f'YouTube {vid} [{html.escape(str(m.get("channel")))}]<br>{html.escape(str(m.get("title"))[:70])}<br>in {o:.1f}s out {o + s["dur"]:.1f}s (source time)'
    if t == "px": c = s["px"]; return f'Pexels {c["id"]} by {html.escape(c["user"])}<br>q: {html.escape(s["asset"][3:])}<br><a href="{c["url"]}">{c["url"][:60]}</a>'
    return html.escape(a)
# ---------- slot_review.html ----------
rows = []
for s in slots:
    fl = "; ".join(s["flags"]); cls = f"s{s['score']}" + (" fl" if any(not x.startswith("short") for x in s["flags"]) or s["score"] < 2 else "")
    ims = "".join(f'<img src="review/f/{os.path.basename(p)}">' for p in FR[s["id"]])
    ov = "<br>".join(html.escape(o) for o in s["ov"])
    rows.append(f'<tr class="{cls}"><td>{s["id"]}<br><small>{s["type"]}</small></td><td>{tc(s["start"])}<br>-{tc(s["end"])}<br><small>{s["dur"]}s / {s["durF"]}f</small></td>'
                f'<td class="n">{html.escape(s["text"])}</td><td><b>{html.escape(s["see"])}</b><br><small>{ov}</small></td><td class="im">{ims}</td>'
                f'<td><small>{src_of(s)}</small></td><td class="sc">{s["score"]}<small>{html.escape(s["note"])}{"<br><i>"+html.escape(fl)+"</i>" if fl else ""}</small></td></tr>')
R = summ["runtime"]
head = f"""<h1>How Donald Trump Lost His $407 Million Plaza Hotel: slot vs narration review</h1>
<p class="w"><b>STATUS: WAITING FOR YOUR APPROVAL.</b> Nothing transcoded, committed, pushed or rendered. Reply "approved" (or list changes by slot id).</p>
<ul><li>Script used: scripts/trump-plaza-script-v2.txt; clip list: scripts/trump.md. VO: scene_01..12.wav, 0.6s breaths, 1.2s + 1.8s title before chapters 02-11, video title card after 01, 1s black before 04/07/09. Total {summ['total']:.1f}s ({int(summ['total']//60)}:{summ['total']%60:04.1f}) incl. 20s end screen. Word times: public/data/vo_words.json (faster-whisper small.en, word_timestamps=True; script words aligned 84-98% per scene, no missing sentences).</li>
<li>Slots: {summ['slots']} | score 2: {summ['score']['2']} ({summ['pct2']}%) | score 1: {summ['score']['1']} | score 0: {summ['score']['0']} | abstract (labelled illustrations + score-1 stock): {summ['abstract_s']}s = {summ['abstract_pct']}% (cap 10%)</li>
<li>Runtime: graphics {R.get('GFX',0):.0f}s, quote cards {R.get('QUOTE',0):.0f}s, stock {R.get('STOCK',0):.0f}s, photos {R.get('PHOTO',0):.0f}s, YouTube clips {R.get('CLIP',0):.0f}s, title cards {R.get('CARD',0):.0f}s</li>
<li>Rule checks: duplicates 0 (Plaza dusk hero used 01/02/12 on purpose) | clips over 8s: 0 | stills over 4s: 0 (tolerance 4.2s) | 3 stills in a row: 0 | Pexels IDs unique.</li>
<li class="w">{len(summ['short'])} slots are under 3s because their narration beat is shorter (e.g. "Eloise lived on the top floor." = 1.6s). That conflicts with "every image/clip >=3s"; I kept narration sync. Say if you prefer merging beats instead.</li>
<li>Rows: amber = score 1 or flagged. Frames: photos = Ken Burns start/mid/end; clips = in/mid/out frames; Pexels = 3 frames from the video; graphics = description placeholder (built at render).</li></ul>"""
css = "body{background:#111;color:#ddd;font:13px system-ui;margin:16px}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #333;padding:4px 6px;vertical-align:top}th{position:sticky;top:0;background:#222}.n{width:20%;font-size:14px}.im img{width:160px;margin-right:2px}.sc{font-size:18px;text-align:center;width:150px}.sc small{display:block;font-size:11px;color:#aaa;text-align:left}tr.s1 td.sc,tr.fl td.sc{color:#fc3}tr.fl td:first-child{background:#5a4210}.w{color:#fc3}small{color:#999}a{color:#8bf}"
open(f"{O}/slot_review.html", "w", encoding="utf-8").write(f"<!doctype html><meta charset=utf-8><title>Trump Plaza slot review</title><style>{css}</style>{head}<table><tr><th>slot</th><th>time</th><th>exact narration</th><th>must SEE / overlays</th><th>chosen asset (3 frames)</th><th>query / source</th><th>score</th></tr>{''.join(rows)}</table>")
# ---------- contact sheets per scene ----------
for sc in range(1, 13):
    ss = [s for s in slots if s["scene"] == sc or (s["type"] == "CARD" and s["scene"] == 0 and sc == 1 and s["start"] < 80) or (s["type"] == "CARD" and s["scene"] == sc)]
    cols = 5; cw, ch = W, H + 96; rowsn = (len(ss) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw + 8, rowsn * ch + 60), (12, 12, 12)); dr = ImageDraw.Draw(sheet)
    dr.text((8, 12), f"Scene {sc:02d}  ({tc(ss[0]['start'])} - {tc(ss[-1]['end'])})  grade: {ss[-1].get('grade')}", fill=(255, 220, 120), font=F30)
    for i, s in enumerate(ss):
        x, y = 4 + (i % cols) * cw, 56 + (i // cols) * ch
        sheet.paste(Image.open(FR[s["id"]][1]).resize((W - 6, H - 4)), (x, y))
        dr.rectangle([x, y, x + 150, y + 20], fill=(0, 0, 0)); dr.text((x + 4, y + 2), f"{s['id']} {tc(s['start'])} {s['dur']}s", fill=(255, 255, 0), font=F14)
        txt = textwrap.wrap(s["text"] or s["see"], 46)[:3]; ovs = "; ".join(o.split(":", 1)[0] + ":" + o.split(":", 1)[1][:28] for o in s["ov"])
        for j, ln in enumerate(txt): dr.text((x + 2, y + H + j * 17), ln, fill=(225, 225, 225), font=F14)
        dr.text((x + 2, y + H + 52), f"{s['type']} | {s['asset'][:40]}", fill=(140, 200, 255), font=F14)
        if ovs: dr.text((x + 2, y + H + 70), ovs[:52], fill=(255, 170, 90), font=F14)
    sheet.save(f"{O}/approval-s{sc:02d}.jpg", quality=84)
# ---------- clip in/out sheet ----------
cl = [s for s in slots if s["type"] == "CLIP"]
sheet = Image.new("RGB", (2 * W + 760, len(cl) * (H + 8) + 50), (12, 12, 12)); dr = ImageDraw.Draw(sheet)
dr.text((8, 10), "YouTube clips: picked IN / OUT frames and the narration line each one sits under", fill=(255, 220, 120), font=F22)
for i, s in enumerate(cl):
    y = 46 + i * (H + 8); sheet.paste(Image.open(FR[s["id"]][0]), (4, y)); sheet.paste(Image.open(FR[s["id"]][2]), (W + 8, y))
    info = src_of(s).replace("<br>", " | "); info = html.unescape(info)
    lines = [f"{s['id']}  {tc(s['start'])}  {s['dur']}s on screen", *textwrap.wrap(info, 80)[:3], *textwrap.wrap('VO: "' + s["text"] + '"', 80)[:3], s["note"][:80]]
    for j, ln in enumerate(lines): dr.text((2 * W + 20, y + 4 + j * 22), ln, fill=(255, 255, 0) if j == 0 else (225, 225, 225), font=F18)
sheet.save(f"{O}/approval-clips.jpg", quality=84)
print("review built:", len(slots), "slots,", len(cl), "clips")
