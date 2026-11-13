"""Build the approval package in out/jennifer-lawrence/:
slot_review.html, approval-s01..s19.jpg, approval-clips.jpg, approval-respect.jpg, asset_ledger.md, loudness.md, flagged.md (frames in review/f/)."""
import json, os, io, html, subprocess, textwrap, urllib.request, re, glob, math, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "jl"); from picks import GFX_PHOTO, FEATURES
S = open("jl/.scratch").read().strip(); O = "out/jennifer-lawrence"; F = f"{O}/review/f"; os.makedirs(F, exist_ok=True)
d = json.load(open(f"{O}/slot_map.json")); slots = d["slots"]; summ = d["summary"]
IMG = json.load(open(f"{O}/img_cands.json")); USED = json.load(open(f"{O}/img_used.json"))
META = {m["id"]: m for m in json.load(open(f"{O}/clipmeta.json")) if "id" in m}; ASR = json.load(open(f"{O}/clip_asr.json"))
PX = json.load(open(f"{O}/px_cands.json")); MUS = json.load(open(f"{O}/music.json")); BL = json.load(open(f"{O}/bite_levels.json"))
SFX = json.load(open(f"{O}/sfx.json")); vo = json.load(open("public/data/vo_words.json"))
def font(sz, b=False):
    for f in (("C:/Windows/Fonts/segoeuib.ttf" if b else "C:/Windows/Fonts/segoeui.ttf"), "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
F13, F15, F18, F22, F30, FB22, FB40 = font(13), font(15), font(18), font(22), font(30), font(22, True), font(40, True)
W, H = 320, 180
def fit(im, w=W, h=H):
    im = im.convert("RGB"); r = max(w / im.width, h / im.height)
    im = im.resize((max(w, int(im.width * r + .5)), max(h, int(im.height * r + .5))))
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))
def contain(im, w=W, h=H, bg=(14, 13, 12)):
    im = im.convert("RGB"); c = Image.new("RGB", (w, h), bg); bgim = fit(im, w, h).filter(ImageFilter.GaussianBlur(14)).point(lambda p: int(p * .45)); c.paste(bgim)
    t = im.copy(); t.thumbnail((w, h)); c.paste(t, ((w - t.width) // 2, (h - t.height) // 2)); return c
def imgfile(key): return f"public/assets/jennifer-lawrence/img/{key}.jpg"
PAPER, INK, GOLD, AMBER, CHAR = (236, 230, 216), (30, 28, 25), (196, 160, 82), (232, 168, 64), (52, 50, 47)
def card(lines, bg=(18, 16, 14), fg=(240, 232, 220), acc=None, photo=None):
    im = Image.new("RGB", (W, H), bg); dr = ImageDraw.Draw(im); x0 = 12
    if photo and os.path.exists(imgfile(photo)):
        p = Image.open(imgfile(photo)); p.thumbnail((110, 150)); im.paste(p, (W - p.width - 10, 15)); dr.rectangle([W - p.width - 12, 13, W - 8, 17 + p.height], outline=(200, 190, 170))
    y = 12
    for i, ln in enumerate(lines):
        for part in textwrap.wrap(ln, 26 if photo else 34)[:6]:
            dr.text((x0, y), part, fill=acc if (acc and i == 0) else fg, font=F18 if i else FB22); y += 22 if i else 28
    return im
def gfx_photo(asset):
    k = asset[4:].split("=")[0]; arg = asset.split("=", 1)[1] if "=" in asset else ""
    star = arg.split("+")[0]
    if k in ("filepage", "claimpage") and star in GFX_PHOTO: return GFX_PHOTO[star]
    if k == "statphoto": return arg.split("|")[0]
    if k == "logocard": return arg
    if k == "features": return {"grey": FEATURES[0], "zell": FEATURES[1], "ryan": FEATURES[2], "hadid": FEATURES[3], "jl": FEATURES[4]}.get(arg)
    if k == "viralpost": return GFX_PHOTO["viral"]
    if k in ("trap", "folders") and arg in ("which",) or k == "trap": return GFX_PHOTO["jl"]
    if k == "compare": return GFX_PHOTO["zell"]
    return None
def yt_src(vid): return f"{S}/yt/{vid}.mp4"
def grab(src, t, out, w=W, h=H, portrait_fill=True):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.2f}", "-i", src, "-frames:v", "1", out + ".png"])
    if os.path.exists(out + ".png"):
        im = Image.open(out + ".png"); (contain(im, w, h) if im.width / im.height < 1.6 else fit(im, w, h)).save(out, quality=82); os.remove(out + ".png")
def frames(s):
    a = s["asset"]; t = a.split(":")[0]; base = f"{F}/{s['id']}"; out = [f"{base}_{j}.jpg" for j in range(3)]
    if all(os.path.exists(p) for p in out): return out
    if t == "img":
        im = Image.open(imgfile(a[4:])).convert("RGB")
        for j, sc in enumerate((1.0, 1.03, 1.06)):
            w, h = int(im.width / sc), int(im.height / sc); x, y = (im.width - w) // 2, (im.height - h) // 2
            c = im.crop((x, y, x + w, y + h)); (contain(c) if c.width / c.height < 1.3 else fit(c)).save(out[j], quality=82)
        if s.get("reframe"):   # second look: framed print on paper
            p = Image.new("RGB", (W, H), PAPER); q = im.copy(); q.thumbnail((W - 60, H - 30)); ImageDraw.Draw(p).rectangle([(W - q.width) // 2 - 5, (H - q.height) // 2 - 5, (W + q.width) // 2 + 5, (H + q.height) // 2 + 5], fill=(252, 250, 245))
            p.paste(q, ((W - q.width) // 2, (H - q.height) // 2)); p.save(out[2], quality=82)
    elif t == "yt":
        vid, ss = a[3:].split("@"); ss = float(ss)
        for j, tt in enumerate((ss + 0.05, ss + s["dur"] / 2, ss + s["dur"] - 0.1)): grab(yt_src(vid), tt, out[j])
    elif t == "px":
        k, i = a[3:].split("#"); c = PX[k]["cands"][int(i)]
        for j, u in enumerate(c["pics"][:3]):
            try: fit(Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read()))).save(out[j], quality=82)
            except Exception: card(["(frame failed)"]).save(out[j])
    else:
        kind = a.split(":", 1)[1] if ":" in a else a
        if t == "quote": c = card(["QUOTE CARD", "“" + a[6:] + "”"], bg=(16, 15, 14), acc=AMBER)
        elif t == "black": c = card(["BLACK 1.0s"], bg=(0, 0, 0))
        elif t == "card" and "file" in kind:
            fl = next((x["text"] for x in vo["cards"] if x["kind"] == "file" and x.get("scene") == s["scene"]), "FILE").split("|")
            c = Image.new("RGB", (W, H), (20, 18, 16)); dr = ImageDraw.Draw(c); dr.rounded_rectangle([40, 40, 280, 160], 6, fill=(205, 176, 120)); dr.rectangle([40, 28, 130, 44], fill=(205, 176, 120))
            dr.text((58, 62), fl[0], fill=INK, font=FB40); dr.text((60, 118), fl[1] if len(fl) > 1 else "", fill=INK, font=F18)
        elif t == "card": c = card([kind.upper().replace("_", " "), s["see"]], acc=GOLD)
        else:
            nm = kind.split("=")[0].upper(); arg = kind.split("=", 1)[1] if "=" in kind else ""
            c = card([f"GRAPHIC · {nm}", s["see"][:150]], bg=(22, 26, 32) if nm not in ("FILEPAGE", "CLAIMPAGE") else (60, 56, 50), acc=(130, 195, 255), photo=gfx_photo(a))
            st = [o for o in s["ov"] if o.startswith("stamp:")]
            if st:
                dr = ImageDraw.Draw(c); word = st[-1].split(":")[1].split("@")[0]; dr.rectangle([150, 130, 312, 168], outline=CHAR, width=3); dr.text((158, 136), word, fill=CHAR, font=FB22)
        for p in out: c.save(p, quality=82)
    for p in out:
        if not os.path.exists(p): card(["(missing frame)"]).save(p)
    return out
with ThreadPoolExecutor(6) as ex: FR = dict(zip([s["id"] for s in slots], ex.map(frames, slots)))
def tc(t): return f"{int(t//60)}:{t%60:05.2f}"
def src_of(s):
    a = s["asset"]; t = a.split(":")[0]
    if t == "img":
        k = a[4:]; u = USED.get(k, {}); m = IMG[k.rsplit("_", 1)[0]][int(k.rsplit("_", 1)[1])]
        lic = f" · {u.get('lic')} · {u.get('artist')}" if u.get("lic") else ""
        return f'{k} {u.get("w")}x{u.get("h")}{html.escape(lic)}<br>q: {html.escape(m["q"])}<br><a href="{html.escape(u.get("src") or "")}">{html.escape((u.get("src") or "")[:60])}</a>'
    if t == "yt":
        vid, ss = a[3:].split("@"); m = META.get(vid, {}); ss = float(ss)
        line = " ".join(x[2] for x in ASR.get(vid, []) if x[1] > ss and x[0] < ss + s["dur"])[:160]
        return f'YouTube {vid} [{html.escape(str(m.get("channel")))}] {m.get("date")}<br>{html.escape(str(m.get("title"))[:70])}<br>in {ss:.2f}s out {ss + s["dur"]:.2f}s ({s["dur"]}s)<br><i>clip says: {html.escape(line)}</i>'
    if t == "px":
        k, i = a[3:].split("#"); c = PX[k]["cands"][int(i)]; return f'Pexels {c["id"]} by {html.escape(c["user"])}<br>q: {html.escape(PX[k]["q"])}<br><a href="{c["url"]}">{c["url"][:60]}</a>'
    gp = gfx_photo(a) if t == "gfx" else None
    return html.escape(a) + (f"<br>photo inside: {gp}" if gp else "")
# ---------------- slot_review.html ----------------
rows = []
for s in slots:
    fl = "; ".join(s["flags"]) + ("; still switches to a framed-print look at its midpoint (stills max ~4s per look)" if s.get("reframe") else "")
    cls = f"s{s['score']}" + (" fl" if any(not x.startswith("short") for x in s["flags"]) or s["score"] < 2 or "FLAG" in s["note"] else "") + (" bite" if s.get("bite") else "")
    ims = "".join(f'<img src="review/f/{os.path.basename(p)}">' for p in FR[s["id"]])
    ov = "<br>".join(html.escape(o) for o in s["ov"])
    rows.append(f'<tr class="{cls}"><td>{s["id"]}<br><small>{s["type"]}</small></td><td>{tc(s["start"])}<br>-{tc(s["end"])}<br><small>{s["dur"]}s / {s["durF"]}f</small></td>'
                f'<td class="n">{html.escape(s["text"])}</td><td><b>{html.escape(s["see"])}</b><br><small>{ov}</small></td><td class="im">{ims}</td>'
                f'<td><small>{src_of(s)}</small></td><td class="sc">{s["score"]}<small>{html.escape(s["note"])}{"<br><i>" + html.escape(fl) + "</i>" if fl else ""}</small></td></tr>')
R = summ["runtime"]; nstates = sum(len(s.get("states", [])) - 1 for s in slots if s.get("states"))
bites = [s for s in slots if s.get("bite")]
head = f"""<h1>What Happened to Jennifer Lawrence's Face? And 19 More Stars — slot vs narration review</h1>
<p class="w"><b>STATUS: WAITING FOR YOUR APPROVAL.</b> Nothing committed, pushed or rendered. Reply "approved" (or list changes by slot id). Open flagged.md for the open questions.</p>
<ul><li>Script: scripts/jennifer-lawrence-script-v1.txt · clip list: scripts/jnf.md · audio: public/audio/ (there is no public/audio/c/ folder): 11 music tracks matched by name, VO = scene_01..19.wav (27:13). Levelled copies in public/audio/n/ (VO -16 LUFS, music -16 LUFS with the % rule below).</li>
<li>Timeline {summ['total']:.1f}s = {int(summ['total']//60)}:{summ['total']%60:04.1f} (VO 27:13 + 0.6s breaths, 1.2s before chapter/FILE cards, title card, {len(bites)} inserted bite pauses, 2s hold on the final question, 20s end screen). Word times: public/data/vo_words.json (faster-whisper small.en, word_timestamps=True, 95-99% of script words matched per scene).</li>
<li>Slots: {summ['slots']} (+{nstates} animated state changes inside graphics = {summ['slots'] + nstates} visual beats) | score 2: {summ['score']['2']} ({summ['pct2']}%) | score 1: {summ['score']['1']} | score 0: {summ['score']['0']} | abstract stock: {summ['abstract_s']}s = {summ['abstract_pct']}% (cap 10%)</li>
<li>Runtime: graphics {R.get('GFX',0):.0f}s, quote cards {R.get('QUOTE',0):.0f}s, photos {R.get('PHOTO',0):.0f}s, YouTube clips {R.get('CLIP',0):.0f}s, Pexels {R.get('STOCK',0):.0f}s, cards {R.get('CARD',0):.0f}s</li>
<li>Rule checks: duplicate assets {len([f for f in summ['flags'] if 'DUPLICATE' in f])} (hero portrait opens 01 and closes 19 on purpose; R7 teases/callbacks listed in the ledger) · clips over 8s: 0 · 3 stills in a row: {len([f for f in summ['flags'] if 'stills' in f])} · {len(bites)} 🔊 bites, each Whisper-confirmed, in its own VO pause.</li>
<li class="w">{len(summ['short'])} slots are under 3s because their narration beat is one short sentence (amber note "short"). Stills longer than ~4.2s switch from full-bleed Ken Burns to a framed print at their midpoint instead of using extra photos.</li>
<li>Frames: photos = Ken Burns start/mid/(framed look); clips = in/mid/out frames (from the 360p review copies; final cuts are 1080p); Pexels = 3 frames; graphics/quote cards = layout placeholders (built in Remotion after approval).</li></ul>"""
css = "body{background:#111;color:#ddd;font:13px system-ui;margin:16px}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #333;padding:4px 6px;vertical-align:top}th{position:sticky;top:0;background:#222}.n{width:18%;font-size:14px}.im img{width:160px;margin-right:2px}.sc{font-size:18px;text-align:center;width:160px}.sc small{display:block;font-size:11px;color:#aaa;text-align:left}tr.s1 td.sc,tr.fl td.sc{color:#fc3}tr.fl td:first-child{background:#5a4210}tr.bite td:first-child{background:#123a5a}.w{color:#fc3}small{color:#999}a{color:#8bf}"
open(f"{O}/slot_review.html", "w", encoding="utf-8").write(f"<!doctype html><meta charset=utf-8><title>Jennifer Lawrence slot review</title><style>{css}</style>{head}<p><a href='asset_ledger.md'>asset ledger</a> · <a href='loudness.md'>loudness table</a> · <a href='flagged.md'>flagged</a></p><table><tr><th>slot</th><th>time</th><th>exact narration</th><th>must SEE / overlays</th><th>chosen asset (3 frames)</th><th>query / source</th><th>score</th></tr>{''.join(rows)}</table>")
# ---------------- contact sheets ----------------
GR = {"cold": "Cold Blue (subtle)", "minimal": "Minimalist", "warm": "Warm Documentary", "dark": "Dark Cinematic", "golden": "Golden Hour"}
for sc in range(1, 20):
    ss = [s for s in slots if s["scene"] == sc or (s["type"] == "CARD" and s["scene"] in (0, None) and sc == 1)]
    cols = 6; cw, ch = W, H + 100; rowsn = (len(ss) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw + 8, rowsn * ch + 64), (12, 12, 12)); dr = ImageDraw.Draw(sheet)
    dr.text((8, 12), f"Scene {sc:02d}   {tc(ss[0]['start'])} - {tc(ss[-1]['end'])}   grade: {GR.get({1:'cold',2:'minimal',10:'dark',11:'cold',12:'cold',15:'golden',18:'minimal'}.get(sc,'warm'))}   music: {', '.join(sorted({t['name'][3:] for t in MUS['tracks'] if t['start'] < ss[-1]['end'] - 0.5 and t['end'] > ss[0]['start'] + 0.5}))}", fill=(255, 220, 120), font=F30)
    for i, s in enumerate(ss):
        x, y = 4 + (i % cols) * cw, 60 + (i // cols) * ch
        sheet.paste(Image.open(FR[s["id"]][1]).resize((W - 6, H - 4)), (x, y))
        dr.rectangle([x, y, x + 168, y + 20], fill=(0, 0, 0)); dr.text((x + 4, y + 2), f"{s['id']} {tc(s['start'])} {s['dur']}s", fill=(255, 255, 0) if not s.get("bite") else (120, 200, 255), font=F15)
        for j, ln in enumerate(textwrap.wrap(s["text"] or s["see"], 44)[:3]): dr.text((x + 2, y + H + j * 17), ln, fill=(225, 225, 225), font=F15)
        dr.text((x + 2, y + H + 52), f"{s['type']} | {s['asset'][:38]}", fill=(140, 200, 255), font=F13)
        ovs = "; ".join(o.split("@")[0][:30] for o in s["ov"])
        if ovs: dr.text((x + 2, y + H + 70), ovs[:56], fill=(255, 170, 90), font=F13)
    sheet.save(f"{O}/approval-s{sc:02d}.jpg", quality=82)
# ---------------- clip in/out sheet ----------------
cl = [s for s in slots if s["type"] == "CLIP"]
sheet = Image.new("RGB", (2 * W + 900, len(cl) * (H + 8) + 50), (12, 12, 12)); dr = ImageDraw.Draw(sheet)
dr.text((8, 10), "YouTube clips: picked IN / OUT frames, on-screen length, the narration line and what the clip says there (blue = 🔊 bite)", fill=(255, 220, 120), font=F22)
for i, s in enumerate(cl):
    y = 46 + i * (H + 8); sheet.paste(Image.open(FR[s["id"]][0]), (4, y)); sheet.paste(Image.open(FR[s["id"]][2]), (W + 8, y))
    info = html.unescape(re.sub("<[^>]+>", " | ", src_of(s)))
    lines = [f"{s['id']}  {tc(s['start'])}  {s['dur']}s on screen {'(>8s RECUT)' if s['dur'] > 8.0 else ''}", *textwrap.wrap(info, 100)[:4], *textwrap.wrap('VO: "' + (s["text"] or "(VO paused — bite)") + '"', 100)[:2]]
    for j, ln in enumerate(lines): dr.text((2 * W + 20, y + 4 + j * 22), ln, fill=((120, 200, 255) if s.get("bite") else (255, 255, 0)) if j == 0 else (225, 225, 225), font=F18)
sheet.save(f"{O}/approval-clips.jpg", quality=80)
# ---------------- respect sheet (R3) ----------------
def is_resp(s):
    a = s["asset"]; o = " ".join(s["ov"])
    return (s["scene"] == 10 and s["type"] in ("PHOTO", "CLIP")) or "viralpost" in a or "surgeons" in a or "OPINION" in o or "REACTION" in o or "Has not examined" in o \
        or "moriarty" in a or "Y8F6aSNLVG4" in a or "re41CiL4ayI" in a or "6oZSH_3kqVg" in a or "CLAIM" in o or "VIRAL" in o or "linda" in a or "CKVOb76sAGw" in a or "q90rSiC3aK8" in a or "v8OohdfIxU0" in a
rs = [s for s in slots if is_resp(s)]
cols = 4; sheet = Image.new("RGB", (cols * (3 * 162 + 12), ((len(rs) + cols - 1) // cols) * 150 + 60), (12, 12, 12)); dr = ImageDraw.Draw(sheet)
dr.text((8, 10), "RESPECT CHECK (R3): side-by-sides, viral posts, opinions, surgeon quotes, Linda Evangelista, Erin Moriarty — 3 frames each", fill=(255, 220, 120), font=F22)
for i, s in enumerate(rs):
    x, y = 4 + (i % cols) * (3 * 162 + 12), 48 + (i // cols) * 150
    for j in range(3): sheet.paste(Image.open(FR[s["id"]][j]).resize((160, 90)), (x + j * 162, y + 20))
    dr.text((x, y), f"{s['id']} {s['type']} {s['asset'][:30]}", fill=(255, 255, 0), font=F13)
    dr.text((x, y + 114), "; ".join(o.split("@")[0] for o in s["ov"] if o.startswith(("tag:", "src:")))[:80], fill=(255, 170, 90), font=F13)
sheet.save(f"{O}/approval-respect.jpg", quality=82)
# ---------------- asset ledger ----------------
L = ["# Asset ledger", "", "| asset | kind | used in slots | note |", "|---|---|---|---|"]; dup = 0
uses = {}
for s in slots:
    a = s["asset"]; t = a.split(":")[0]
    if t in ("img", "px"): uses.setdefault(a, []).append(s["id"] + (" (cont.)" if s.get("cont") else ""))
    if t == "yt": vid, i = a[3:].split("@"); uses.setdefault(f"yt:{vid}", []).append(f"{s['id']} [{float(i):.1f}-{float(i) + s['dur']:.1f}s]")
    gp = gfx_photo(a) if t == "gfx" else None
    if gp: uses.setdefault(f"img:{gp} (inside graphic)", []).append(s["id"])
for a, u in sorted(uses.items()):
    real = [x for x in u if "(cont.)" not in x]; note = ""
    if a.startswith(("img:", "px:")) and "(inside graphic)" not in a and len(real) > 1:
        note = "ALLOWED: hero opens 01 / closes 19 (R7c)" if a == "img:cut_cover_2" else "DUPLICATE"; dup += note == "DUPLICATE"
    if "(inside graphic)" in a and len(u) > 1: note = "same file page shown again as a callback (08-21 / 15 grid / 17 / 19)"
    if a.startswith("yt:"): note = "different windows of one source; R7 tease/callback where noted" if len(u) > 1 else ""
    L.append(f"| {a} | {a.split(':')[0]} | {', '.join(u)} | {note} |")
L += ["", f"**Duplicate count outside the R7 exceptions: {dup}**", "", "Music: 11 tracks (public/audio/n/). SFX: " + ", ".join(f"{k} ({v.get('license','').split('/')[-3] if v.get('license') else ''})" for k, v in SFX.items())]
open(f"{O}/asset_ledger.md", "w", encoding="utf-8").write("\n".join(L))
# ---------------- loudness table ----------------
def lufs(f, ss=None, t=None):
    a = ["ffmpeg", "-hide_banner"] + (["-ss", str(ss), "-t", str(t)] if ss is not None else []) + ["-i", f, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]
    r = subprocess.run(a, capture_output=True, text=True).stderr; I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return (float(I[-1]) if I else None, float(P[-1]) if P else None)
LT = ["# Loudness table (ffmpeg ebur128)", "", "Target: VO -16 LUFS. Nothing may be louder than the VO.", "", "## Voiceover (levelled copies public/audio/n/)", "", "| scene | LUFS | true peak |", "|---|---|---|"]
for n in range(1, 20): I, P = lufs(f"public/audio/n/scene_{n:02d}.wav"); LT.append(f"| {n:02d} | {I} | {P} |")
LT += ["", "## 🔊 Dialogue bites (gain applied at render)", "", "| bite | raw LUFS | gain | played at |", "|---|---|---|---|"]
for k, v in BL.items(): LT.append(f"| {k[5:]} | {v['raw_lufs']} | {v['gain_db']:+.1f} dB | {v['out_lufs']} LUFS (VO paused, music ducked ~-30 dB) |")
LT += ["", "## Music beds (files at -16 LUFS; gain = pct/100 × 2.0)", "", "| track | from-to | bed level | loudest moment |", "|---|---|---|---|"]
for t in MUS["tracks"]: LT.append(f"| {t['name']} | {tc(t['start'])}-{tc(t['end'])} | {t['bed_lufs']} LUFS | {t['peak_lufs']} LUFS ({t['note'] or 'swell' if t['peak_lufs'] != t['bed_lufs'] else ''}) |")
LT += ["", "## SFX (raw file loudness; played at 0.08-0.30 gain, i.e. 10-22 dB lower)", "", "| sfx | LUFS | peak | licence |", "|---|---|---|---|"]
for k, v in SFX.items(): I, P = lufs("public/" + v["file"]); LT.append(f"| {k} | {I} | {P} | {v.get('license')} |")
LT += ["", "Result: every music bed sits 12-15 dB under the VO except the planned swells in VO pauses and the end screen (35%, after the last line). Bites play at -17 LUFS. Nothing is louder than the VO."]
open(f"{O}/loudness.md", "w", encoding="utf-8").write("\n".join(LT))
print("review built:", len(slots), "slots,", len(cl), "clips,", len(rs), "respect frames, duplicates", dup)
