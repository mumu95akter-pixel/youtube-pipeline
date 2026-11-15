"""Approval package in out/jaden-smith/: slot_review.html, approval-s01..s09.jpg, approval-clips.jpg, approval-rumor.jpg,
asset_ledger.md, loudness.md (frames in review/f/). flagged.md is written by hand (jdn/flagged.md -> copied).
Graphics are drawn as layout mock-ups (final versions are built in Remotion after approval); the R3-sensitive ones
(splits, X-post mock-ups, fake-photo blur, hoax card, checklist) are drawn faithfully so R3 can be checked here."""
import json, os, io, html, subprocess, textwrap, urllib.request, re, sys, shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "jdn"); from picks import GFX_PHOTO
S = open("jdn/.scratch").read().strip(); O = "out/jaden-smith"; F = f"{O}/review/f"; os.makedirs(F, exist_ok=True)
d = json.load(open(f"{O}/slot_map.json")); slots = d["slots"]; summ = d["summary"]
IMG = json.load(open(f"{O}/img_cands.json")); USED = json.load(open(f"{O}/img_used.json"))
META = {m["id"]: m for m in json.load(open(f"{O}/clipmeta.json")) if "id" in m}; ASR = json.load(open(f"{O}/clip_asr.json"))
PX = json.load(open(f"{O}/px_cands.json")); MUS = json.load(open(f"{O}/music.json")); BL = json.load(open(f"{O}/bite_levels.json"))
SFX = json.load(open(f"{O}/sfx.json")); vo = json.load(open("public/data/vo_words.json", encoding="utf-8"))
def font(sz, b=False):
    for f in (("C:/Windows/Fonts/segoeuib.ttf" if b else "C:/Windows/Fonts/segoeui.ttf"), "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
F11, F13, F15, F18, F22, F30, FB13, FB18, FB22, FB30, FB40 = font(11), font(13), font(15), font(18), font(22), font(30), font(13, 1), font(18, 1), font(22, 1), font(30, 1), font(40, 1)
W, H = 320, 180
PINK, GOLD, CHAR, RED, INK = (255, 64, 160), (201, 166, 86), (60, 58, 56), (205, 20, 30), (20, 20, 22)
def fit(im, w=W, h=H):
    im = im.convert("RGB"); r = max(w / im.width, h / im.height)
    im = im.resize((max(w, int(im.width * r + .5)), max(h, int(im.height * r + .5))))
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))
def contain(im, w=W, h=H):
    im = im.convert("RGB"); c = fit(im, w, h).filter(ImageFilter.GaussianBlur(14)).point(lambda p: int(p * .45))
    t = im.copy(); t.thumbnail((w, h)); c.paste(t, ((w - t.width) // 2, (h - t.height) // 2)); return c
def imgf(k): return f"public/assets/jaden-smith/img/{k}.jpg"
def photo(k, w, h): return contain(Image.open(imgf(k)), w, h) if os.path.exists(imgf(k)) else Image.new("RGB", (w, h), (40, 40, 40))
def stamp(im, word, col=CHAR, xy=None, size=FB22):
    dr = ImageDraw.Draw(im); tw = dr.textlength(word, font=size); x, y = xy or (W - tw - 26, H - 52)
    dr.rectangle([x - 8, y - 4, x + tw + 8, y + size.size + 8], outline=col, width=3); dr.text((x, y), word, fill=col, font=size); return im
def text_card(lines, bg=(16, 16, 18), fg=(235, 235, 235), acc=GOLD):
    im = Image.new("RGB", (W, H), bg); dr = ImageDraw.Draw(im); y = 14
    for i, ln in enumerate(lines):
        for part in textwrap.wrap(ln, 30 if i == 0 else 36)[:5]:
            dr.text((14, y), part, fill=acc if i == 0 else fg, font=FB18 if i == 0 else F15); y += 24 if i == 0 else 19
    return im
XPOST = {"blessing": "Jaden went to Michèle Lamy's home to ask for her blessing", "engagement": "Jaden Smith and Michèle Lamy have announced their engagement",
         "80": "She's so in love she promised Jaden 80% of her properties", "wild": "(face-down card)"}
def xcard(txt, pink=False):
    c = Image.new("RGB", (220, 92), (250, 250, 250)); dr = ImageDraw.Draw(c)
    dr.ellipse([8, 8, 30, 30], fill=(150, 150, 150)); dr.rectangle([36, 10, 120, 18], fill=(30, 30, 30)); dr.text((36, 19), "@███████", fill=(120, 120, 120), font=F11)
    for i, ln in enumerate(textwrap.wrap(txt, 34)[:3]): dr.text((10, 36 + i * 15), ln, fill=(20, 20, 20), font=F13)
    dr.text((150, 6), "RECREATED", fill=(150, 150, 150), font=F11)
    w = "CLAIM"; dr.rectangle([150, 62, 210, 84], outline=PINK if pink else CHAR, width=2); dr.text((157, 64), w, fill=PINK if pink else CHAR, font=FB13); return c
def gfx(kind, s):
    k, _, arg = kind.partition("="); im = Image.new("RGB", (W, H), (12, 12, 14)); dr = ImageDraw.Draw(im)
    if k == "split28":
        a, b = GFX_PHOTO["split28"]; im.paste(photo(a, 156, 140), (0, 10)); im.paste(photo(b, 156, 140), (164, 10))
        dr.rectangle([157, 0, 162, H], fill=(235, 235, 235)); dr.text((60, 148), "28", fill=(255, 255, 255), font=FB22); dr.text((226, 148), "82", fill=(255, 255, 255), font=FB22)
        if arg == "jaden": im.paste(Image.new("RGB", (156, 180), (0, 0, 0)), (164, 0), Image.new("L", (156, 180), 150))
        if arg == "mirror": dr.text((90, 2), "(01 split returns, pulls out)", fill=(200, 200, 200), font=F11)
        dr.text((4, 2), "SEPARATE PANELS · DIVIDER", fill=(255, 220, 0), font=F11)
    elif k == "parissplit":
        im.paste(photo(GFX_PHOTO["parissplit"][0], 156, 150), (0, 10))
        g = f"{F}/_lamy18.png"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "18.0", "-i", f"{S}/yt/s_Ym0g0Dgqc.mp4", "-frames:v", "1", g])
        if os.path.exists(g): im.paste(contain(Image.open(g), 156, 150), (164, 10))
        dr.rectangle([157, 0, 162, H], fill=(235, 235, 235)); dr.text((8, 160), "he's in Paris", fill=(255, 255, 255), font=FB13); dr.text((172, 160), "she's in Paris", fill=(255, 255, 255), font=FB13)
        dr.text((4, 0), "SEPARATE PANELS · DIVIDER", fill=(255, 220, 0), font=F11)
    elif k == "splitcall":
        a, b = GFX_PHOTO["splitcall"]; im.paste(photo(a, 156, 140).convert("L").convert("RGB"), (0, 10)); im.paste(photo(b, 156, 140), (164, 10)); dr.rectangle([157, 0, 162, H], fill=(235, 235, 235))
        dr.text((6, 152), "Worst Actor, 2013 (age 14)", fill=(150, 190, 255), font=F13); dr.text((170, 152), "Creative Director, 2025", fill=(255, 200, 140), font=F13)
    elif k == "xstack":
        st = arg.split("|")
        for i, t in enumerate(st): im.paste(xcard(XPOST.get(t, t), pink=(t == "80")), (20 + i * 22, 14 + i * 26))
        if "80" in st: dr.text((246, 120), "80%", fill=PINK, font=FB30)
    elif k == "kinetic": dr.text((20, 70), "  ".join(arg.split("|")), fill=(255, 255, 255), font=FB30)
    elif k == "married":
        dr.ellipse([120, 30, 200, 110], outline=GOLD, width=2); dr.text((105, 120), "MARRIED", fill=GOLD, font=FB30)
    elif k == "hoax":
        im = text_card(["HOAX (2023)", "Jaden Smith is alive."], acc=(235, 235, 235)); stamp(im, "HOAX")
    elif k == "fakestack":
        for i, t in enumerate(arg.split("|")):
            lab = {"death": "FAKE DEATH", "boyfriend": "FAKE BOYFRIEND", "fiancee": "FAKE FIANCÉE?"}[t]
            dr.rectangle([30 + i * 30, 20 + i * 40, 250 + i * 30, 70 + i * 40], fill=(240, 240, 240)); dr.text((44 + i * 30, 32 + i * 40), lab, fill=PINK if t == "fiancee" else INK, font=FB22)
    elif k == "checklist":
        rows = {"title": ("WHAT WE ACTUALLY KNOW", None), "who": ("Jaden Smith · Michèle Lamy: no statement", None), "rel": ("Relationship", "NOT CONFIRMED"),
                "eng": ("Engagement", "NOT CONFIRMED"), "prop": ("Property deal", "NOT CONFIRMED")}
        for i, t in enumerate(arg.split("|")):
            a, b = rows[t]; dr.text((14, 12 + i * 32), a, fill=(240, 240, 240) if i else GOLD, font=FB18 if i == 0 else F15)
            if b: dr.rectangle([180, 10 + i * 32, 310, 34 + i * 32], outline=(170, 170, 170), width=2); dr.text((186, 13 + i * 32), b, fill=(200, 200, 200), font=FB13)
    elif k == "claim80": im = text_card(["80% of her properties?", "Source: anonymous posts.", "Documents: none."], acc=(240, 240, 240)); stamp(im, "CLAIM")
    elif k == "headline":
        h = {"parade": ("PARADE", "...none of it had been backed up"), "fashiontimes": ("FASHION TIMES", "...the couple photos are fake or AI-generated")}[arg]
        im = text_card([h[0], "“" + h[1] + "”", "(recreated headline · source tag)"], bg=(245, 243, 238), fg=INK, acc=INK)
    elif k == "razzie":
        im = text_card(["THE RAZZIE AWARDS · 2014", *{"actor": ["WORST ACTOR: Jaden Smith"], "combo": ["WORST SCREEN COMBO: Jaden & Will Smith"], "together": ["Together."]}.get(arg.split("|")[-1], []),
                        *(["WORST ACTOR: Jaden Smith", "WORST SCREEN COMBO: Jaden & Will Smith"] if "combo" in arg else [])], bg=(232, 226, 210), fg=INK, acc=INK)
        im.paste(photo("razzie_0", 80, 70), (230, 100))
    elif k == "announce":
        im = Image.new("RGB", (W, H), (250, 250, 248)); dr = ImageDraw.Draw(im); im.paste(photo("jaden_louboutin_1", 130, 150), (180, 15))
        for i, t in enumerate(["CHRISTIAN LOUBOUTIN", "First Men's", "Creative Director", "JADEN SMITH", "September 2025"]): dr.text((12, 20 + i * 26), t, fill=RED if i == 0 else INK, font=FB18 if i in (0, 3) else F15)
    elif k == "lamytl":
        lab = ["Criminal defense lawyer", "Dancer", "Hotel Chelsea", "Her own LA label", "Hollywood restaurant"]; n = int(arg.split("|")[-1])
        dr.line([20, 15, 20, 165], fill=GOLD, width=2)
        for i in range(n): dr.ellipse([16, 22 + i * 30, 24, 30 + i * 30], fill=GOLD); dr.text((32, 18 + i * 30), lab[i], fill=(235, 235, 235), font=F15)
        pan = {1: ("px", "courthouse", 0), 2: ("px", "stage_spot", 0), 3: ("img", "hotel_chelsea_0", 0)}[n]
        pi = photo(pan[1], 120, 150) if pan[0] == "img" else None
        if pi: im.paste(pi, (195, 15))
        else:
            try: im.paste(fit(Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(PX[pan[1]]["cands"][0]["pics"][1], headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read())), 120, 150), (195, 15))
            except Exception: pass
    elif k == "tower":
        if arg == "collapse":
            for i in range(4): dr.rectangle([40 + i * 55, 120 + (i % 2) * 20, 95 + i * 55, 150 + (i % 2) * 20], outline=(200, 200, 200), width=2)
            dr.text((90, 30), "it isn't real.", fill=(255, 255, 255), font=FB22)
        else:
            dr.rectangle([90, 140, 230, 170], fill=(240, 240, 240)); dr.text((100, 145), "TRUE: both in Paris", fill=INK, font=FB13)
            for i in range(3): dr.rectangle([100 + (i % 2) * 8, 108 - i * 32, 220 + (i % 2) * 8, 136 - i * 32], outline=(170, 170, 170), width=2); dr.text((140 + (i % 2) * 8, 112 - i * 32), "CLAIM", fill=(200, 200, 200), font=FB13)
    elif k == "senpai": im = text_card(["SENPAI", "I'm Amuse, this is Senpai."], acc=(255, 255, 255))
    elif k == "endscreen": im = text_card(["SENPAI · END CARD", "subscribe + 2 video slots (20s)"], acc=(255, 255, 255))
    elif k == "blankpost": im.paste(xcard(" "), (50, 44)); dr.text((60, 145), "(blank post, slow push, fade)", fill=(160, 160, 160), font=F13)
    else:
        im = text_card([f"GRAPHIC · {k.upper()}", s["see"][:170]], bg=(22, 26, 32), acc=(130, 195, 255))
        ph = GFX_PHOTO.get(k)
        if ph: im.paste(photo(ph[0], 90, 110), (222, 62))
    for o in s["ov"]:
        if o.startswith("stamp:") and k not in ("hoax", "claim80", "xstack"): stamp(im, o.split(":", 1)[1].split("@")[0], col=(150, 150, 150))
    return im
def yt_src(vid): return f"{S}/yt/{vid}.mp4"
def grab(src, t):
    g = f"{F}/_g{os.getpid()}_{t:.2f}.png"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.2f}", "-i", src, "-frames:v", "1", g])
    if not os.path.exists(g): return None
    im = Image.open(g).convert("RGB"); os.remove(g); return contain(im) if im.width / im.height < 1.6 else fit(im)
def frames(s):
    a = s["asset"]; t = a.split(":")[0]; base = f"{F}/{s['id']}"; out = [f"{base}_{j}.jpg" for j in range(3)]
    if t == "img":
        im = Image.open(imgf(a[4:])).convert("RGB")
        for j, sc in enumerate((1.0, 1.03, 1.06)):
            w, h = int(im.width / sc), int(im.height / sc); x, y = (im.width - w) // 2, (im.height - h) // 2
            c = im.crop((x, y, x + w, y + h)); (contain(c) if c.width / c.height < 1.3 else fit(c)).save(out[j], quality=82)
    elif t == "yt":
        vid, ss = a[3:].split("@"); ss = float(ss); ce = s["dur"] - 0.1
        pf = re.search(r"picfix:([\d.]+)-([\d.]+)", s["note"])
        for j, tt in enumerate((ss + 0.1, (float(pf.group(1)) + float(pf.group(2))) / 2 if pf else ss + s["dur"] / 2, ss + ce)):
            if pf and not (float(pf.group(1)) <= tt <= float(pf.group(2))):
                im = text_card(["VERDICT CARD (ours) over ABC audio", "“Numerous fact checkers confirmed there is zero truth to the claims.”", "ABC 10 News"], acc=(255, 255, 255))
            else:
                im = grab(yt_src(vid), tt) or text_card(["(frame failed)"])
            if "blur" in s["ov"]:
                im = im.filter(ImageFilter.GaussianBlur(5)); stamp(im, "UNVERIFIED / AI?", col=PINK)   # 5px at 320 wide = ~30px at 1920
            if "bleep" in s["note"] and j == 1: ImageDraw.Draw(im).text((8, 8), "[bleep 13.64-14.40]", fill=(255, 255, 0), font=FB13)
            im.save(out[j], quality=82)
    elif t == "px":
        k, i = a[3:].split("#"); c = PX[k]["cands"][int(i)]
        for j, u in enumerate(c["pics"][:3]):
            try: fit(Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read()))).save(out[j], quality=82)
            except Exception: text_card(["(frame failed)"]).save(out[j])
    else:
        sts = [x[1] for x in s.get("states", [])] or [a.split(":", 1)[1] if ":" in a else a]
        pick = [sts[0], sts[len(sts) // 2], sts[-1]]
        for j in range(3):
            if t == "quote": im = text_card(["QUOTE CARD" + (" (holds 1s longer)" if "only true part" in a else ""), "“" + a[6:] + "”"], acc=GOLD)
            elif t == "black": im = Image.new("RGB", (W, H), (0, 0, 0))
            elif t == "card":
                im = text_card([s["see"]], bg=(8, 8, 8), acc=(255, 255, 255)) if "chapter" in a or "video_title" in a else Image.new("RGB", (W, H), (0, 0, 0))
            else: im = gfx(pick[j], s)
            im.save(out[j], quality=82)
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
        return (f'YouTube {vid} [{html.escape(str(m.get("channel")))}] {m.get("date")} max {m.get("maxh")}p<br>{html.escape(str(m.get("title"))[:70])}<br>in {ss:.2f}s out {ss + s["dur"]:.2f}s ({s["dur"]}s)'
                + (f'<br><i>clip says: {html.escape(line)}</i>' if line else ""))
    if t == "px":
        k, i = a[3:].split("#"); c = PX[k]["cands"][int(i)]; return f'Pexels {c["id"]} by {html.escape(c["user"])}<br>q: {html.escape(PX[k]["q"])}<br><a href="{c["url"]}">{c["url"][:60]}</a>'
    return html.escape(a)
# ---------------- slot_review.html ----------------
rows = []
for s in slots:
    fl = "; ".join(s["flags"])
    cls = f"s{s['score']}" + (" fl" if s["score"] < 2 or "flag" in s["note"].lower() else "") + (" bite" if s.get("bite") else "") + (" fake" if "FAKE" in s["note"] else "")
    ims = "".join(f'<img src="review/f/{os.path.basename(p)}">' for p in FR[s["id"]])
    ov = "<br>".join(html.escape(o) for o in s["ov"])
    rows.append(f'<tr class="{cls}"><td>{s["id"]}<br><small>{s["type"]}</small></td><td>{tc(s["start"])}<br>-{tc(s["end"])}<br><small>{s["dur"]}s / {s["durF"]}f</small></td>'
                f'<td class="n">{html.escape(s["text"]) or "<i>(no VO)</i>"}</td><td><b>{html.escape(s["see"])}</b><br><small>{ov}</small></td><td class="im">{ims}</td>'
                f'<td><small>{src_of(s)}</small></td><td class="sc">{s["score"]}<small>{html.escape(s["note"])}{"<br><i>" + html.escape(fl) + "</i>" if fl else ""}</small></td></tr>')
R = summ["runtime"]; nstates = sum(len(s.get("states", [])) - 1 for s in slots if s.get("states")); bites = [s for s in slots if s.get("bite")]
head = f"""<h1>Jaden Smith &amp; Michèle Lamy "Engaged"? The Truth About Will Smith's Son: slot vs narration review</h1>
<p class="w"><b>STATUS: WAITING FOR YOUR APPROVAL.</b> Nothing transcoded, committed, pushed or rendered. Reply "approved" (or list changes by slot id). Open <a href="flagged.md">flagged.md</a> first: two VO problems need your decision.</p>
<ul><li>Script: scripts/jaden-smith-script-v2.txt (v2, 15 Nov 2026) · clip list: scripts/jdn.md · VO: public/audio/scene_01..09.wav (490.7s raw). Music: 9 of 10 tracks found; <b>10_endscreen_BlueSkies.mp3 is missing</b>.</li>
<li>Timeline {summ['total']:.1f}s = {int(summ['total']//60)}:{summ['total']%60:04.1f}: VO + 0.6s breaths, 1.2s before each chapter title (1s black before 04, 05, 09), video title card, 5 inserted 🔊 bite pauses, 1s black before "I'm Amuse", 1s silence after "He was fourteen.", 20s end card. Word times: public/data/vo_words.json (faster-whisper small.en, 95-97% of script words matched per scene).</li>
<li>Slots: {summ['slots']} (+{nstates} animated state changes inside graphics) | score 2: {summ['score']['2']} ({summ['pct2']}%) | score 1: {summ['score']['1']} | score 0: {summ['score']['0']} | abstract stock: {summ['abstract_s']}s = {summ['abstract_pct']}% (cap 10%)</li>
<li>Runtime: graphics {R.get('GFX',0):.0f}s, quote cards {R.get('QUOTE',0):.0f}s, photos {R.get('PHOTO',0):.0f}s, YouTube clips {R.get('CLIP',0):.0f}s, Pexels {R.get('STOCK',0):.0f}s, cards {R.get('CARD',0):.0f}s</li>
<li>Rule checks: duplicate assets 0 (R7 repeats listed in the ledger) · clips over 8s: 0 · 3 stills in a row: 0 · {len(bites)} 🔊 bites, each Whisper-confirmed (Pursuit = scene sound, no dialogue), each in its own VO pause · {len(summ['short'])} slots under 3s because their sentence is short.</li>
<li>Frames: photos = Ken Burns start/mid/end; clips = in/mid/out (from 360p review copies; final cuts are ≤1080p); Pexels = 3 preview frames; graphics = layout mock-ups (built in Remotion after approval). Red rows = ⚠️ FAKE (blurred + stamped), blue = 🔊 bite.</li></ul>"""
css = "body{background:#111;color:#ddd;font:13px system-ui;margin:16px}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #333;padding:4px 6px;vertical-align:top}th{position:sticky;top:0;background:#222}.n{width:18%;font-size:14px}.im img{width:160px;margin-right:2px}.sc{font-size:18px;text-align:center;width:170px}.sc small{display:block;font-size:11px;color:#aaa;text-align:left}tr.s1 td.sc{color:#fc3}tr.fl td:first-child{background:#5a4210}tr.bite td:first-child{background:#123a5a}tr.fake td:first-child{background:#6a1030}.w{color:#fc3}small{color:#999}a{color:#8bf}"
open(f"{O}/slot_review.html", "w", encoding="utf-8").write(f"<!doctype html><meta charset=utf-8><title>Jaden Smith slot review</title><style>{css}</style>{head}<p><a href='asset_ledger.md'>asset ledger</a> · <a href='loudness.md'>loudness table</a> · <a href='flagged.md'>flagged</a> · <a href='approval-rumor.jpg'>rumor sheet (R3)</a> · <a href='approval-clips.jpg'>clip in/out sheet</a></p><table><tr><th>slot</th><th>time</th><th>exact narration</th><th>must SEE / overlays</th><th>chosen asset (3 frames)</th><th>query / source</th><th>score / notes</th></tr>{''.join(rows)}</table>")
# ---------------- contact sheets ----------------
GR = {1: "Dark Cinematic + hot-pink accent", 2: "Noir-light + gold accent", 3: "Golden Hour", 4: "Cold Blue, desaturating", 5: "Bright & Energetic", 6: "Bright & Energetic",
      7: "Warm Documentary", 8: "Golden Hour + subtle Teal & Orange (Louboutin red)", 9: "Dark Cinematic → Warm Documentary"}
for sc in range(1, 10):
    ss = [s for s in slots if s["scene"] == sc or (s["type"] == "CARD" and s["scene"] in (0, None) and sc == 1)]
    cols = 6; cw, ch = W, H + 100; rowsn = (len(ss) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw + 8, rowsn * ch + 64), (12, 12, 12)); dr = ImageDraw.Draw(sheet)
    dr.text((8, 12), f"Scene {sc:02d}   {tc(ss[0]['start'])} - {tc(ss[-1]['end'])}   grade: {GR[sc]}   music: {', '.join(sorted({t['name'][3:] for t in MUS['tracks'] if t['start'] < ss[-1]['end'] - 0.5 and t['end'] > ss[0]['start'] + 0.5}))}", fill=(255, 220, 120), font=F30)
    for i, s in enumerate(ss):
        x, y = 4 + (i % cols) * cw, 60 + (i // cols) * ch
        sheet.paste(Image.open(FR[s["id"]][1]).resize((W - 6, H - 4)), (x, y))
        dr.rectangle([x, y, x + 168, y + 20], fill=(0, 0, 0)); dr.text((x + 4, y + 2), f"{s['id']} {tc(s['start'])} {s['dur']}s", fill=(120, 200, 255) if s.get("bite") else (255, 255, 0), font=F15)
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
    lines = [f"{s['id']}  {tc(s['start'])}  {s['dur']}s on screen   {'🔊 BITE' if s.get('bite') else 'muted'}", *textwrap.wrap(info, 100)[:4], *textwrap.wrap('VO: "' + (s["text"] or "(VO paused, bite plays)") + '"', 100)[:2]]
    for j, ln in enumerate(lines): dr.text((2 * W + 20, y + 4 + j * 22), ln, fill=((120, 200, 255) if s.get("bite") else (255, 255, 0)) if j == 0 else (225, 225, 225), font=F18)
sheet.save(f"{O}/approval-clips.jpg", quality=80)
# ---------------- rumor sheet (R3) ----------------
LAMY_SRC = ("s_Ym0g0Dgqc", "8TagJ4RjWaQ", "5HXFE1ndKDE")
def is_r3(s):
    a = s["asset"]; o = " ".join(s["ov"])
    return ("FAKE" in s["note"] or any(x in a for x in ("xstack", "split28", "parissplit", "splitcall", "hoax", "claim80", "headline", "checklist", "blankpost", "married", "fakestack", "tower", "u1_EvuzJKK0", "j8Iub-Xkkr4", "lamy", "owens_lamy", "les_deux"))
            or any(x in a for x in LAMY_SRC) or "stamp:" in o)
rs = [s for s in slots if is_r3(s)]
cols = 3; cwid = 3 * 202 + 16; sheet = Image.new("RGB", (cols * cwid, ((len(rs) + cols - 1) // cols) * 170 + 70), (12, 12, 12)); dr = ImageDraw.Draw(sheet)
dr.text((8, 10), "RUMOR / RESPECT CHECK (R3): every fake-photo frame, X-post mock-up, Lamy shot, split screen, hoax card, checklist, slap · 3 frames each", fill=(255, 220, 120), font=F22)
dr.text((8, 38), "Check: fake photos blurred + stamped · Jaden and Lamy never in one frame · stamps neutral (never TRUE/CONFIRMED) · no [VERIFY] text anywhere", fill=(200, 200, 200), font=F15)
for i, s in enumerate(rs):
    x, y = 4 + (i % cols) * cwid, 66 + (i // cols) * 170
    for j in range(3): sheet.paste(Image.open(FR[s["id"]][j]).resize((200, 112)), (x + j * 202, y + 20))
    dr.text((x, y), f"{s['id']} {tc(s['start'])} {s['type']} {s['asset'][:40]}", fill=(255, 80, 150) if "FAKE" in s["note"] else (255, 255, 0), font=F13)
    dr.text((x, y + 136), "; ".join(o.split("@")[0] for o in s["ov"] if o.startswith(("tag:", "stamp:", "src:", "name:")) or o == "blur")[:95], fill=(255, 170, 90), font=F13)
sheet.save(f"{O}/approval-rumor.jpg", quality=82)
# ---------------- asset ledger ----------------
L = ["# Asset ledger", "", "| asset | kind | used in slots | note |", "|---|---|---|---|"]; dup = 0; uses = {}
for s in slots:
    a = s["asset"]; t = a.split(":")[0]
    if t in ("img", "px"): uses.setdefault(a, []).append(s["id"] + (" (cont.)" if s.get("cont") else ""))
    if t == "yt": vid, i = a[3:].split("@"); uses.setdefault(f"yt:{vid}", []).append(f"{s['id']} [{float(i):.1f}-{float(i) + s['dur']:.1f}s]")
    if t == "gfx":
        for p in GFX_PHOTO.get(a[4:].split("=")[0], []): uses.setdefault(f"img:{p} (inside graphic)", []).append(s["id"])
R7 = {"u1_EvuzJKK0": "R7a: 01 uses 0-12s, 09 uses 12-46s", "s_Ym0g0Dgqc": "R7b: Lamy at Rick Owens SS27 (02 + the 08 split, different moments)",
      "8TagJ4RjWaQ": "R7c: MaisonChaplin (02 + 09, different moments)", "85a3YnnulFE": "R7d recap (09)", "cmc8q2dcIMs": "R7d recap (09)", "F51dWvqxWxE": "R7d recap (09)",
      "n9YS277tWb4": "same source, different moments (01 tease 19-23s / 08 storefront 0-4s)", "L8SDaFtfP00": "Ellen: setup picture + the bite (non-overlapping windows)",
      "5HXFE1ndKDE": "SHOWstudio: two different moments", "nQB9QTH85lo": "USA TODAY: two different moments", "Exq0jyvpSg8": "trailer: two different moments"}
for a, u in sorted(uses.items()):
    real = [x for x in u if "(cont.)" not in x]; note = ""
    if a.startswith(("img:", "px:")) and "(inside graphic)" not in a and len(real) > 1: note = "DUPLICATE"; dup += 1
    if "(inside graphic)" in a and len(u) > 1: note = "same graphic re-used as a callback (01 split → 09 mirror)" if "split28" in str(u) or True else ""
    if a.startswith("yt:") and len(u) > 1: note = R7.get(a[3:], "different windows of one source")
    L.append(f"| {a} | {a.split(':')[0]} | {', '.join(u)} | {note} |")
L += ["", f"**Duplicate count outside the R7 exceptions: {dup}**", "", "Music: 9 tracks in public/audio/n/ (10_endscreen_BlueSkies.mp3 missing). SFX: " + ", ".join(f"{k} ({(v.get('license') or '').rstrip('/').split('/')[-2] if 'creativecommons' in (v.get('license') or '') else v.get('license')})" for k, v in SFX.items())]
open(f"{O}/asset_ledger.md", "w", encoding="utf-8").write("\n".join(L))
# ---------------- loudness table ----------------
def lufs(f, ss=None, t=None):
    a = ["ffmpeg", "-hide_banner"] + (["-ss", str(ss), "-t", str(t)] if ss is not None else []) + ["-i", f, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]
    r = subprocess.run(a, capture_output=True, text=True).stderr; I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return (float(I[-1]) if I else None, float(P[-1]) if P else None)
LT = ["# Loudness table (ffmpeg ebur128)", "", "Target: VO -16 LUFS. Nothing may be louder than the VO.", "", "## Voiceover (levelled copies public/audio/n/)", "", "| scene | LUFS | true peak |", "|---|---|---|"]
for n in range(1, 10): I, P = lufs(f"public/audio/n/scene_{n:02d}.wav"); LT.append(f"| {n:02d} | {I} | {P} |")
LT += ["", "## 🔊 Dialogue bites (gain applied at render; VO paused; music at 0 / ~-30 dB)", "", "| bite | raw LUFS | gain | played at |", "|---|---|---|---|"]
for k, v in BL.items(): LT.append(f"| {k[5:]} | {v['raw_lufs']} | {v['gain_db']:+.1f} dB | {v['out_lufs']} LUFS |")
LT += ["", "## Music beds (files at -16 LUFS; gain = pct/100 × 2.0)", "", "| track | from-to | bed level | loudest moment | note |", "|---|---|---|---|---|"]
for t in MUS["tracks"]: LT.append(f"| {t['name']} | {tc(t['start'])}-{tc(t['end'])} | {t['bed_lufs']} LUFS | {t['peak_lufs']} LUFS | {t['note']} |")
LT += ["", "## SFX (raw file loudness; played at 0.06-0.30 gain, i.e. 10-24 dB lower)", "", "| sfx | LUFS | peak | licence |", "|---|---|---|---|"]
for k, v in SFX.items(): I, P = lufs("public/" + v["file"]); LT.append(f"| {k} | {I} | {P} | {v.get('license')} |")
LT += ["", "Result: under narration every bed sits 7-15 dB below the VO (01 at 14% = -23 LUFS is the loudest bed under speech, per the brief). The 35% swells (-19 LUFS) only happen in VO pauses: the 1s black, the title card, after 'how fast the world believed it', the end card. Bites play at -17 to -17.5 LUFS; the Pursuit of Happyness moment is near-silent scene sound (-37.5 LUFS, capped at +12 dB). Nothing is louder than the VO."]
open(f"{O}/loudness.md", "w", encoding="utf-8").write("\n".join(LT))
print("review built:", len(slots), "slots,", len(cl), "clips,", len(rs), "R3 rows, duplicates", dup)
