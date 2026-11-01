"""Contact sheet for the Kim video edit plan.

Reads renders/kim.json and public/ assets, produces:
  out/kim/contact_sheet.html   — visual grid: one card per slot
  out/kim/contact_sheet.txt    — plain-text summary for quick scan

Usage: py kim_contact.py
"""
import json, os, subprocess, base64, html, re
from pathlib import Path

JSON   = "renders/kim.json"
OUT    = "out/kim"
HTML   = f"{OUT}/contact_sheet.html"
TXT    = f"{OUT}/contact_sheet.txt"
THUMB  = f"{OUT}/thumbs"
PUBLIC = "public"
os.makedirs(THUMB, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

data     = json.load(open(JSON))
slots    = data.get("slots", [])
overlays = data.get("overlays", [])
chapters = data.get("chapters", [])   # scene boundary objects: start/end ms
voice    = data.get("voice", [])
music    = data.get("music", [])
sfx      = data.get("sfx", [])

# ------------------------------------------------------------------ helpers

def ms_str(ms):
    s = ms / 1000
    return f"{int(s // 60)}:{int(s % 60):02d}.{int((s % 1) * 10)}"

def scene_of(t_ms):
    for i, ch in enumerate(chapters):
        if ch["start"] <= t_ms < ch["end"]:
            return i + 1
    return len(chapters)   # last scene

def extract_thumb(src, out_path, time_s=0.5):
    if os.path.exists(out_path):
        return True
    try:
        r = subprocess.run(
            ["ffmpeg", "-y", "-ss", str(time_s), "-i", src,
             "-vframes", "1", "-vf", "scale=320:-1", out_path],
            capture_output=True, timeout=15
        )
        return r.returncode == 0 and os.path.exists(out_path)
    except Exception:
        return False

def to_b64(path):
    try:
        data_bytes = open(path, "rb").read()
        ext = Path(path).suffix.lstrip(".")
        mime = "jpeg" if ext in ("jpg", "jpeg") else ext
        return f"data:image/{mime};base64,{base64.b64encode(data_bytes).decode()}"
    except Exception:
        return ""

# ------------------------------------------------------------------ thumbnails

print("Building thumbnails…", flush=True)
thumb_map = {}

for i, slot in enumerate(slots):
    fpath = slot.get("file", "")
    stype = slot.get("type", "")

    if stype == "black":
        thumb_map[i] = ""
        continue

    full  = os.path.join(PUBLIC, fpath)

    if stype == "image":
        uri = to_b64(full) if os.path.exists(full) else ""
        thumb_map[i] = uri
    elif stype == "video":
        thumb_out = os.path.join(THUMB, f"slot_{i:03d}.jpg")
        if os.path.exists(full):
            ok = extract_thumb(full, thumb_out, time_s=0.5)
        else:
            ok = False
            print(f"  MISSING video: {fpath}", flush=True)
        thumb_map[i] = to_b64(thumb_out) if ok else ""
    else:
        thumb_map[i] = ""

# ------------------------------------------------------------------ overlay index by time window

def ovs_in(t0, t1):
    return [ov for ov in overlays
            if not (ov.get("start", 0) + ov.get("dur", 0) <= t0
                    or ov.get("start", 0) >= t1)]

# ------------------------------------------------------------------ plain-text

lines_txt = []
lines_txt.append("KIM CONTACT SHEET")
lines_txt.append(f"Total: {ms_str(data.get('total_ms', 0))}  |  {len(slots)} slots  |  {len(overlays)} overlays")
lines_txt.append("=" * 80)

missing_files = []
for i, slot in enumerate(slots):
    t0    = slot.get("start", 0)
    t1    = slot.get("end", t0)
    dur   = t1 - t0
    sc    = scene_of(t0)
    grade = slot.get("grade") or "-"
    ftype = slot.get("type", "?")
    fpath = slot.get("file", "?")
    is_black = (ftype == "black")
    full  = os.path.join(PUBLIC, fpath) if not is_black else ""
    exists = is_black or (fpath != "?" and os.path.exists(full))
    if not exists and fpath != "?":
        missing_files.append(fpath)
    status = "BLACK" if is_black else ("OK" if exists else "MISSING")
    ovs = ovs_in(t0, t1)
    ov_str = ", ".join(o.get("kind", "?") for o in ovs)
    lines_txt.append(
        f"[{i:02d}] sc{sc} {ftype:<6} {ms_str(t0)}-{ms_str(t1)} ({dur//1000}s)  "
        f"grade={grade:<7} {status:<8}  {fpath}"
    )
    if ov_str:
        lines_txt.append(f"     overlays: {ov_str}")

lines_txt.append("")
lines_txt.append("SCENES (chapters)")
for i, ch in enumerate(chapters):
    lines_txt.append(f"  sc{i+1}  {ms_str(ch['start'])}-{ms_str(ch['end'])}")

lines_txt.append("")
lines_txt.append("VOICE SEGMENTS")
for v in voice:
    sc = scene_of(v.get("out_start", 0))
    lines_txt.append(
        f"  sc{sc}  {ms_str(v.get('out_start', 0))}-{ms_str(v.get('out_start', 0) + v.get('src_end', 0) - v.get('src_start', 0))}  "
        f"gain={v.get('gain', 1):.3f}  {v.get('file', '?')}"
    )

lines_txt.append("")
lines_txt.append("MUSIC")
for m in music:
    lines_txt.append(f"  {m.get('file','?')}  {ms_str(m.get('start',0))}-{ms_str(m.get('end',0))}")

open(TXT, "w", encoding="utf-8").write("\n".join(lines_txt))
print(f"  Wrote {TXT}", flush=True)

# ------------------------------------------------------------------ HTML

CARD_W = 320

def badge(label, color="#444"):
    return f'<span style="background:{color};color:#fff;padding:1px 5px;border-radius:3px;font-size:10px;margin-right:2px">{html.escape(str(label))}</span>'

grade_colors = {
    "warm": "#b5651d", "cool": "#4682b4", "bright": "#cc2200",
    "archive": "#555", "bright_red": "#900"
}

card_htmls = []
prev_sc = None
html_sections = []   # list of (sc_number, list_of_card_html)
current_cards = []

for i, slot in enumerate(slots):
    t0    = slot.get("start", 0)
    t1    = slot.get("end", t0)
    sc    = scene_of(t0)
    grade = slot.get("grade") or "-"
    ftype = slot.get("type", "?")
    fpath = slot.get("file", "?")
    is_black = (ftype == "black")
    full   = os.path.join(PUBLIC, fpath) if not is_black else ""
    exists = is_black or (fpath != "?" and os.path.exists(full))
    uri    = thumb_map.get(i, "")
    ovs    = ovs_in(t0, t1)
    dur_s  = (t1 - t0) / 1000
    ref    = slot.get("ref", "")

    if sc != prev_sc:
        if current_cards:
            html_sections.append((prev_sc, current_cards))
        current_cards = []
        prev_sc = sc

    gc = grade_colors.get(grade, "#333")
    bc = "#555" if is_black else ("#c00" if not exists else "#1a5c1a")
    status_label = "BLACK" if is_black else ("OK" if exists else "MISSING")

    if is_black:
        img_html = (f'<div style="width:100%;height:160px;background:#000;'
                    f'display:flex;align-items:center;justify-content:center;'
                    f'color:#333;font-size:12px">■ BLACK</div>')
    elif uri:
        img_html = f'<img src="{uri}" style="width:100%;height:160px;object-fit:cover;display:block">'
    else:
        bg = "#c00" if not exists else "#222"
        icon = "⚠ MISSING" if not exists else "▪ no thumb"
        img_html = (f'<div style="width:100%;height:160px;background:{bg};'
                    f'display:flex;align-items:center;justify-content:center;'
                    f'color:#fff;font-size:13px">{icon}</div>')

    ov_tags = "".join(
        badge(o.get("kind","?"), "#2a6496") for o in ovs
    ) if ovs else '<span style="color:#555;font-size:10px">—</span>'

    card = f"""
<div style="width:{CARD_W}px;background:#1e1e1e;border-radius:5px;overflow:hidden;
            margin:4px;display:inline-block;vertical-align:top;
            border:2px solid {'#c00' if not exists else '#2a2a2a'}">
  {img_html}
  <div style="padding:7px;font-family:monospace;color:#ccc;font-size:10px;line-height:1.4">
    <div style="margin-bottom:3px">
      {badge(f'#{i}','#555')} {badge(f'sc{sc}','#333')} {badge(ftype)} {badge(grade,gc)} {badge(status_label,bc)}
    </div>
    <div style="color:#999;word-break:break-all">{html.escape(fpath)}</div>
    <div style="color:#777;margin-top:1px">{ms_str(t0)} → {ms_str(t1)} &nbsp; <b style="color:#aaa">{dur_s:.1f}s</b></div>
    <div style="margin-top:3px">{ov_tags}</div>
  </div>
</div>"""
    current_cards.append(card)

if current_cards:
    html_sections.append((prev_sc, current_cards))

SCENE_NAMES = {
    1: "Open",
    2: "Not My Book",
    3: "Uganda, 2018",
    4: "In Her Own Words",
    5: "What's Left Out",
    6: "The Word",
    7: "The End",
}

html_body = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Kim Contact Sheet</title>
<style>
body {{ background:#111; color:#ccc; font-family:monospace; padding:16px; margin:0; }}
h1   {{ color:#fff; font-size:18px; margin-bottom:4px; }}
h2   {{ color:#e0c080; font-size:13px; margin:18px 0 6px; border-bottom:1px solid #333; padding-bottom:4px; }}
.stats {{ color:#888; font-size:11px; margin-bottom:14px; }}
.warn  {{ color:#f80; font-weight:bold; }}
</style>
</head>
<body>
<h1>Kim Contact Sheet — "Lewis Hamilton Called Kim His Girlfriend. Then Her Book Dropped"</h1>
<div class="stats">
  Total: <b>{ms_str(data.get('total_ms',0))}</b> &nbsp;|&nbsp;
  {len(slots)} slots &nbsp;|&nbsp;
  {len(overlays)} overlays &nbsp;|&nbsp;
  {len(chapters)} scenes &nbsp;|&nbsp;
  <span class="{'warn' if missing_files else ''}">{len(missing_files)} missing files</span>
</div>
"""

if missing_files:
    html_body += '<div style="background:#400;padding:8px;border-radius:4px;margin-bottom:12px;color:#fcc;font-size:11px">'
    html_body += '<b>MISSING FILES:</b><br>'
    for fp in missing_files:
        html_body += f'&nbsp;&nbsp;{html.escape(fp)}<br>'
    html_body += '</div>'

for sc_num, cards in html_sections:
    ch_idx = sc_num - 1
    ch = chapters[ch_idx] if ch_idx < len(chapters) else {}
    sc_name = SCENE_NAMES.get(sc_num, f"Scene {sc_num}")
    sc_range = f"{ms_str(ch.get('start',0))} – {ms_str(ch.get('end',0))}" if ch else ""
    html_body += f'<h2>Scene {sc_num}: {sc_name} &nbsp;<span style="color:#666;font-weight:normal">{sc_range}</span></h2>'
    html_body += '<div>'
    for c in cards:
        html_body += c
    html_body += '</div>'

html_body += "</body></html>"

open(HTML, "w", encoding="utf-8").write(html_body)
print(f"  Wrote {HTML}", flush=True)

print(f"\nContact sheet: {len(slots)} slots, {len(missing_files)} missing files")
if missing_files:
    print("  MISSING:")
    for fp in missing_files:
        print(f"    {fp}")
else:
    print("  All files present.")
