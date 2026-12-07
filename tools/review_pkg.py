"""Review package from public/data/slot_map.json (picture only; text/graphic cards are drawn as
plain placeholders here, the real ones are animated in Remotion).
  out/allison-mack/review/sheets/scene_NN.jpg  one contact sheet per scene, a frame every 2 s with timecode
  out/allison-mack/review/slots/<id>.jpg       mid-slot frame per slot
  out/allison-mack/review/slot_review.html     each slot: words, what the viewer must see, chosen frame, score
Frames are grabbed one ffmpeg call at a time (foreground). Usage: python tools/review_pkg.py [sheets|slots|html|all]
"""
import html
import json
import os
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = json.load(open(os.path.join(ROOT, "public", "data", "slot_map.json"), encoding="utf-8"))
OUT = os.path.join(ROOT, "out", "allison-mack", "review")
TW, TH = 384, 216
A = {a["uid"]: a for a in SM["assets"]}


def font(n, bold=True):
    try:
        return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", n)
    except OSError:
        return ImageFont.load_default()


def tc(t):
    return f"{int(t // 60):02d}:{t % 60:05.2f}"


def card(lines, sub, bg=(18, 18, 22)):
    im = Image.new("RGB", (TW, TH), bg)
    d = ImageDraw.Draw(im)
    y = 40
    for ln in textwrap.wrap(lines, 30)[:5]:
        d.text((16, y), ln, fill=(235, 235, 235), font=font(17))
        y += 24
    d.text((16, TH - 28), sub, fill=(255, 196, 0), font=font(13))
    return im


def video_frame(path, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", path, "-frames:v", "1",
                        "-vf", f"scale={TW}:{TH}", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    import io
    try:
        return Image.open(io.BytesIO(r.stdout)).convert("RGB")
    except Exception:  # noqa: BLE001
        return card("FRAME MISSING", path.split("/")[-1], (90, 0, 0))


def photo_frame(path):
    im = Image.open(os.path.join(ROOT, path)).convert("RGB")
    im.thumbnail((TW, TH))
    bg = Image.new("RGB", (TW, TH), (10, 10, 10))
    bg.paste(im, ((TW - im.width) // 2, (TH - im.height) // 2))
    return bg


def frame_at(t):
    """(image, slot id, asset uid) at global time t."""
    for c in SM["cards"]:
        if c["start"] <= t < c["end"]:
            return card(c["text"], "ACT CARD", (8, 8, 8)), "act", "card"
    s = next((x for x in SM["slots"] if x["start"] <= t < x["end"]), None)
    if s is None:
        return Image.new("RGB", (TW, TH), (0, 0, 0)), "-", "gap"
    for u in s["placed"]:
        a = A[u]
        if a["start"] <= t < a["end"] + 1e-6:
            break
    k = a["kind"]
    if k == "C":
        return video_frame(os.path.join(ROOT, a["file"]), a["offset"] + (t - a["start"])), s["id"], u
    if k == "S":
        return video_frame(os.path.join(ROOT, a["file"]), t - a["start"]), s["id"], u
    if k == "P":
        return photo_frame(a["file"]), s["id"], u
    sub = ("TEXT " if k == "T" else "GFX ") + a["id"]
    return card(a["text"], sub, (24, 20, 30) if k == "G" else (18, 18, 22)), s["id"], u


def label(im, top, bottom, score=None):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, TW, 20), fill=(0, 0, 0))
    d.text((4, 2), top, fill=(255, 255, 255), font=font(14))
    d.rectangle((0, TH - 18, TW, TH), fill=(0, 0, 0))
    d.text((4, TH - 17), bottom[:52], fill=(200, 200, 200), font=font(12, False))
    if score is not None:
        col = {2: (40, 170, 70), 1: (220, 160, 0), 0: (200, 30, 30)}[score]
        d.rectangle((TW - 22, 0, TW, 20), fill=col)
        d.text((TW - 16, 2), str(score), fill=(255, 255, 255), font=font(14))
    return im


def scene_bounds():
    out = {}
    for s in SM["slots"]:
        b = out.setdefault(s["scene"], [s["start"], s["end"]])
        b[0], b[1] = min(b[0], s["start"]), max(b[1], s["end"])
    for c in SM["cards"]:
        out[c["scene"]][0] = min(out[c["scene"]][0], c["start"])
    return out


def sheets():
    d = os.path.join(OUT, "sheets")
    os.makedirs(d, exist_ok=True)
    score = {s["id"]: s["score"] for s in SM["slots"]}
    for sc, (t0, t1) in scene_bounds().items():
        ts = [t0 + 0.05 + 2 * i for i in range(int((t1 - t0) // 2) + 1) if t0 + 0.05 + 2 * i < t1]
        cols = 6
        rows = (len(ts) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (TW + 4), 40 + rows * (TH + 4)), (14, 17, 23))
        dr = ImageDraw.Draw(sheet)
        dr.text((8, 10), f"{sc}: {SM['scene_titles'].get(sc, '')}  ({tc(t0)}-{tc(t1)}, frame every 2 s)",
                fill=(240, 240, 240), font=font(20))
        for i, t in enumerate(ts):
            im, sid, uid = frame_at(t)
            a = A.get(uid)
            what = (a.get("key") or a.get("file", "").split("/")[-1] or a.get("id", "")) if a else uid
            label(im, f"{tc(t)}  {sid}", f"{uid} {what}", score.get(sid))
            sheet.paste(im, ((i % cols) * (TW + 4), 40 + (i // cols) * (TH + 4)))
        p = os.path.join(d, f"{sc}.jpg")
        sheet.save(p, quality=82)
        print(f"{sc}: {len(ts)} frames -> {p}", flush=True)


def slots():
    d = os.path.join(OUT, "slots")
    os.makedirs(d, exist_ok=True)
    for s in SM["slots"]:
        p = os.path.join(d, f"{s['id']}.jpg")
        if os.path.exists(p):
            continue
        t = (s["start"] + min(s["end"], s["start"] + 6)) / 2
        im, _, _ = frame_at(t)
        im.save(p, quality=85)
    print("slot frames done", flush=True)


def page():
    sm = SM["summary"]
    rows = []
    for s in SM["slots"]:
        asd = []
        for u in s["placed"]:
            a = A[u]
            if a["kind"] == "C":
                asd.append(f"CLIP {a['key']} {a['in']:.1f}-{a['out']:.1f}s")
            elif a["kind"] in "SP":
                asd.append(f"{'STOCK' if a['kind'] == 'S' else 'PHOTO'} {a['file'].split('/')[-1]}: {a.get('note', '')}")
            else:
                asd.append(f"{'TEXT' if a['kind'] == 'T' else 'GFX'} {a['id']}: {a['text']}")
        rows.append(f"<tr class='s{s['score']}'><td>{s['id']}<br><small>{tc(s['start'])}-{tc(s['end'])}</small></td>"
                    f"<td>{html.escape(s['words'])}</td><td>{html.escape(s['see'])}</td>"
                    f"<td><img src='slots/{s['id']}.jpg' width=288></td>"
                    f"<td>{'<br>'.join(html.escape(x) for x in asd)}</td><td class='sc'>{s['score']}</td></tr>")
    doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Allison Mack: slot review</title>
<style>body{{font:14px system-ui,sans-serif;background:#111;color:#ddd;margin:20px}}table{{border-collapse:collapse;width:100%}}
td,th{{border-bottom:1px solid #333;padding:6px;vertical-align:top}}th{{text-align:left;position:sticky;top:0;background:#222}}
.sc{{font-size:22px;font-weight:bold;text-align:center}}.s2 .sc{{color:#4c4}}.s1 .sc{{color:#eb0}}.s0 .sc{{color:#e33}}
small{{color:#888}}</style></head><body>
<h1>Slot review: "A Slave As Well As A Master"</h1>
<p>{sm['slots']} slots · score 2: {sm['score2']} ({sm['pct2']}%) · score 1: {sm['score1']} · score 0: {sm['score0']} ·
abstract footage {sm['abstract_s']} s ({sm['abstract_pct']}%) · runtime {tc(sm['runtime_s'])} ({sm['frames']} frames).
Text/graphic cards are shown as plain placeholders; contact sheets per scene: <a href="sheets/">sheets/</a></p>
<table><tr><th>slot</th><th>words</th><th>viewer must see</th><th>chosen frame</th><th>asset</th><th>score</th></tr>
{''.join(rows)}</table></body></html>"""
    open(os.path.join(OUT, "slot_review.html"), "w", encoding="utf-8").write(doc)
    print("slot_review.html written")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    os.makedirs(OUT, exist_ok=True)
    if what in ("sheets", "all"):
        sheets()
    if what in ("slots", "all"):
        slots()
    if what in ("html", "all"):
        page()
