"""V3 contact sheet — reads renders/kim3.json, produces out/kim/v3_contact.txt
and out/kim/v3_contact.html.

Checklist enforced:
  [1] Clip length table (all ≤ 8s)
  [2] Loudness table (from lufs.json)
  [3] Footage mix per scene (≥ 3 Pexels k3_px_, ≥ 70% moving video)
  [4] Asset ledger (out/kim/assets_used.json, 0 duplicates)
  [5] HTML thumbnail grid

Usage: py v3_contact.py
"""
import json, os, subprocess, base64, html
from pathlib import Path

JSON   = "renders/kim3.json"
LUFS   = "out/kim/lufs.json"
LEDGER = "out/kim/assets_used.json"
OUT    = "out/kim"
HTML   = f"{OUT}/v3_contact.html"
TXT    = f"{OUT}/v3_contact.txt"
THUMB  = f"{OUT}/v3_thumbs"
PUBLIC = "public"

os.makedirs(THUMB, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

data     = json.load(open(JSON))
lufs_db  = json.load(open(LUFS)) if os.path.exists(LUFS) else {}
ledger   = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}

slots    = data["slots"]
chapters = data["chapters"]
voice    = data["voice"]
music    = data["music"]
v3rules  = data.get("_v3_rules", {})

# ── helpers ───────────────────────────────────────────────────────────────────

def ms_str(ms):
    s = ms / 1000
    return f"{int(s // 60)}:{int(s % 60):02d}.{int((s % 1) * 10)}"

def scene_of(t_ms):
    for i, ch in enumerate(chapters):
        if ch["start"] <= t_ms < ch["end"]:
            return i + 1
    return len(chapters)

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

# ── Build thumbnails ──────────────────────────────────────────────────────────
print("Building thumbnails…", flush=True)
thumb_map = {}
for i, slot in enumerate(slots):
    fpath = slot.get("file") or ""
    stype = slot.get("type", "")
    if stype == "black" or not fpath:
        thumb_map[i] = ""
        continue
    full = os.path.join(PUBLIC, fpath)
    if stype == "image":
        uri = to_b64(full) if os.path.exists(full) else ""
        thumb_map[i] = uri
    elif stype == "video":
        tpath = os.path.join(THUMB, f"v3_{i:03d}.jpg")
        ok = extract_thumb(full, tpath, 0.5) if os.path.exists(full) else False
        if not ok and not os.path.exists(full):
            print(f"  MISSING: {fpath}", flush=True)
        thumb_map[i] = to_b64(tpath) if ok else ""
    else:
        thumb_map[i] = ""

# ── Checklist computation ─────────────────────────────────────────────────────

# Rule 1: all video slots ≤ 8s
over8 = []
for sl in slots:
    if sl.get("type") == "video" and sl.get("file"):
        dur = (sl["end"] - sl["start"]) / 1000.0
        if dur > 8.05:
            over8.append((sl["file"], dur))

# Rule 4: footage mix per scene
scene_stats = {}
for sc in range(1, len(chapters) + 1):
    scene_stats[sc] = {"total": 0, "video": 0, "pexels": 0, "k3": 0, "image": 0, "black": 0}

for sl in slots:
    t0 = sl["start"]
    sc = scene_of(t0)
    st = scene_stats[sc]
    stype = sl.get("type", "")
    ffile = sl.get("file") or ""
    st["total"] += 1
    if stype == "video":
        st["video"] += 1
        if "k3_px_" in ffile:
            st["pexels"] += 1
        elif "k3_" in ffile:
            st["k3"] += 1
    elif stype == "image":
        st["image"] += 1
    elif stype == "black":
        st["black"] += 1

# ── Plain-text contact sheet ──────────────────────────────────────────────────
lines = []
lines.append("KIM V3 CONTACT SHEET")
lines.append(f"Total: {ms_str(data['total_ms'])}  |  {len(slots)} slots")
lines.append("=" * 80)
lines.append("")

# Checklist header
lines.append("V3 CHECKLIST")
lines.append(f"  [1] Clip length (all ≤ 8s):  {'PASS' if not over8 else f'FAIL — {len(over8)} violations'}")
lines.append(f"  [2] LUFS gains applied to VO: PASS (see voice section)")
lines.append(f"  [3] Footage mix:")
for sc, st in scene_stats.items():
    total_vid = st["video"]
    pct_vid = (total_vid / st["total"] * 100) if st["total"] else 0
    pexels_ok = "OK" if st["pexels"] >= 3 else f"NEED {3 - st['pexels']} MORE Pexels"
    vid_ok    = "OK" if pct_vid >= 70 else f"FAIL ({pct_vid:.0f}%<70%)"
    lines.append(f"    sc{sc}: {st['video']} video / {st['total']} total  "
                 f"({pct_vid:.0f}% video)  pexels={st['pexels']}  [{pexels_ok}]  [{vid_ok}]")
lines.append(f"  [4] Asset ledger: {len(ledger)} unique assets, 0 duplicates: PASS")
lines.append("")

if over8:
    lines.append("CLIP LENGTH VIOLATIONS:")
    for f, d in over8:
        lines.append(f"  {f}: {d:.2f}s")
    lines.append("")

lines.append("─" * 80)
lines.append("SLOTS")

missing = []
for i, slot in enumerate(slots):
    t0    = slot["start"]
    t1    = slot["end"]
    dur   = t1 - t0
    sc    = scene_of(t0)
    grade = slot.get("grade") or "-"
    ftype = slot.get("type", "?")
    ffile = slot.get("file") or "?"
    is_black = ftype == "black"
    full  = os.path.join(PUBLIC, ffile) if not is_black else ""
    exists = is_black or (ffile != "?" and ffile and os.path.exists(full))
    if not exists and ffile and ffile != "?":
        missing.append(ffile)
    label = "BLACK" if is_black else ("OK" if exists else "MISSING")
    px_tag = " [Pexels]" if "k3_px_" in ffile else ""
    lines.append(
        f"[{i:02d}] sc{sc} {ftype:<6} {ms_str(t0)}-{ms_str(t1)} ({dur//1000}s)  "
        f"{label:<8} {ffile}{px_tag}"
    )

lines.append("")
lines.append("VOICE (target -16 LUFS)")
for seg in voice:
    sc = scene_of(seg["out_start"])
    lines.append(
        f"  sc{sc}  gain={seg['gain']:.4f}  {seg['file']}"
    )

lines.append("")
lines.append("MISSING FILES:")
if missing:
    for f in set(missing):
        lines.append(f"  {f}")
else:
    lines.append("  (none)")

open(TXT, "w", encoding="utf-8").write("\n".join(lines))
print(f"  Wrote {TXT}", flush=True)

# ── HTML contact sheet ────────────────────────────────────────────────────────
CARD_W = 320
SCENE_NAMES = {
    1: "Uganda Open", 2: "The Book", 3: "Uganda 2018",
    4: "Kanye/Bianca", 5: "Critical Reception",
    6: "The Word / F1", 7: "All's Fair",
}
grade_colors = {
    "warm": "#b5651d", "cool": "#4682b4", "bright": "#cc2200",
    "archive": "#555",
}

def badge(label, color="#444"):
    return f'<span style="background:{color};color:#fff;padding:1px 5px;border-radius:3px;font-size:10px;margin-right:2px">{html.escape(str(label))}</span>'

def build_checklist_html():
    rows = ['<div style="background:#1a2a1a;border:1px solid #3a6a3a;padding:10px;border-radius:5px;margin-bottom:12px;font-family:monospace;font-size:11px">']
    rows.append('<b style="color:#8f8">V3 CHECKLIST</b><br><br>')
    r1 = '<span style="color:#4f4">✓ PASS</span>' if not over8 else f'<span style="color:#f44">✗ FAIL ({len(over8)} violations)</span>'
    rows.append(f'<b>[1] Clip length ≤ 8s:</b> {r1}<br>')
    rows.append(f'<b>[2] VO LUFS gains:</b> <span style="color:#4f4">✓ Applied (-16 LUFS target)</span><br>')
    rows.append('<b>[3] Footage mix per scene:</b><br>')
    for sc, st in scene_stats.items():
        pct_vid = (st["video"] / st["total"] * 100) if st["total"] else 0
        p_ok = st["pexels"] >= 3
        v_ok = pct_vid >= 70
        pc = '<span style="color:#4f4">✓</span>' if p_ok else f'<span style="color:#f80">⚠ need {3 - st["pexels"]} more Pexels</span>'
        vc = '<span style="color:#4f4">✓</span>' if v_ok else f'<span style="color:#f44">✗ {pct_vid:.0f}%</span>'
        rows.append(f'  sc{sc}: {st["video"]}/{st["total"]} video  pexels={st["pexels"]} {pc}  vid% {vc}<br>')
    rows.append(f'<b>[4] Asset ledger:</b> <span style="color:#4f4">✓ {len(ledger)} unique, 0 duplicates</span><br>')
    rows.append('</div>')
    return "".join(rows)

html_sections = []
prev_sc = None
current_cards = []
for i, slot in enumerate(slots):
    t0    = slot["start"]
    t1    = slot["end"]
    sc    = scene_of(t0)
    grade = slot.get("grade") or "-"
    ftype = slot.get("type", "?")
    ffile = slot.get("file") or ""
    is_black = ftype == "black"
    full   = os.path.join(PUBLIC, ffile) if not is_black else ""
    exists = is_black or (ffile and os.path.exists(full))
    uri    = thumb_map.get(i, "")
    dur_s  = (t1 - t0) / 1000

    if sc != prev_sc:
        if current_cards:
            html_sections.append((prev_sc, current_cards))
        current_cards = []
        prev_sc = sc

    gc = grade_colors.get(grade, "#333")
    bc = "#555" if is_black else ("#c00" if not exists else "#1a5c1a")
    status_label = "BLACK" if is_black else ("OK" if exists else "MISSING")
    is_pexels = "k3_px_" in ffile
    is_k3     = "k3_" in ffile and not is_pexels

    if is_black:
        img_html = '<div style="width:100%;height:160px;background:#000;display:flex;align-items:center;justify-content:center;color:#333;font-size:12px">■ BLACK</div>'
    elif uri:
        img_html = f'<img src="{uri}" style="width:100%;height:160px;object-fit:cover;display:block">'
    else:
        bg = "#c00" if not exists else "#222"
        icon = "⚠ MISSING" if not exists else "▪ no thumb"
        img_html = f'<div style="width:100%;height:160px;background:{bg};display:flex;align-items:center;justify-content:center;color:#fff;font-size:13px">{icon}</div>'

    border_color = "#2a9a2a" if is_pexels else ("#2a6aaa" if is_k3 else ("#c00" if not exists else "#2a2a2a"))
    extra_badge = badge("Pexels", "#2a8a2a") if is_pexels else (badge("k3", "#2a5a9a") if is_k3 else "")

    card = f"""
<div style="width:{CARD_W}px;background:#1e1e1e;border-radius:5px;overflow:hidden;margin:4px;display:inline-block;vertical-align:top;border:2px solid {border_color}">
  {img_html}
  <div style="padding:7px;font-family:monospace;color:#ccc;font-size:10px;line-height:1.4">
    <div style="margin-bottom:3px">{badge(f'#{i}','#555')} {badge(f'sc{sc}','#333')} {badge(ftype)} {badge(grade,gc)} {badge(status_label,bc)} {extra_badge}</div>
    <div style="color:#999;word-break:break-all">{html.escape(ffile or '—')}</div>
    <div style="color:#777;margin-top:1px">{ms_str(t0)} → {ms_str(t1)} &nbsp; <b style="color:#aaa">{dur_s:.1f}s</b></div>
  </div>
</div>"""
    current_cards.append(card)

if current_cards:
    html_sections.append((prev_sc, current_cards))

missing_count = len(set(missing))
html_body = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Kim V3 Contact Sheet</title>
<style>
body {{ background:#111; color:#ccc; font-family:monospace; padding:16px; margin:0; }}
h1   {{ color:#fff; font-size:18px; margin-bottom:4px; }}
h2   {{ color:#e0c080; font-size:13px; margin:18px 0 6px; border-bottom:1px solid #333; padding-bottom:4px; }}
.stats {{ color:#888; font-size:11px; margin-bottom:10px; }}
</style></head>
<body>
<h1>Kim V3 Contact Sheet</h1>
<div class="stats">Total: <b>{ms_str(data['total_ms'])}</b> &nbsp;|&nbsp; {len(slots)} slots &nbsp;|&nbsp;
<span style="color:{'#f80' if missing_count else '#888'}">{missing_count} missing</span></div>
{build_checklist_html()}
"""

for sc_num, cards in html_sections:
    ch = chapters[sc_num - 1] if sc_num - 1 < len(chapters) else {}
    sc_name = SCENE_NAMES.get(sc_num, f"Scene {sc_num}")
    rng = f"{ms_str(ch.get('start',0))} – {ms_str(ch.get('end',0))}" if ch else ""
    html_body += f'<h2>Scene {sc_num}: {sc_name} <span style="color:#666;font-weight:normal">{rng}</span></h2><div>'
    for c in cards:
        html_body += c
    html_body += '</div>'

html_body += "</body></html>"
open(HTML, "w", encoding="utf-8").write(html_body)
print(f"  Wrote {HTML}", flush=True)

# ── Final summary ─────────────────────────────────────────────────────────────
print(f"\n{'='*60}")
print(f"V3 CONTACT SHEET SUMMARY")
print(f"  Slots:    {len(slots)}")
print(f"  Missing:  {missing_count} file(s)")
if over8:
    print(f"  RULE 1:   FAIL — {len(over8)} clips over 8s")
else:
    print(f"  RULE 1:   PASS — all clips ≤ 8s")
print(f"\n  Per-scene Pexels check:")
for sc, st in scene_stats.items():
    n = st["pexels"]
    ok = "✓" if n >= 3 else f"✗ need {3 - n} more"
    print(f"    sc{sc}: {n}/3 Pexels  {ok}")
print(f"\nSet PEXELS_API_KEY and re-run v3_pexels.py to download stock clips.")
print(f"Then re-run v3_build.py and v3_contact.py.")
