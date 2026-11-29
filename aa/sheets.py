"""Contact sheets + review files for the approval gate -> out/adult-actresses-then-vs-now/
approval-era1..4.jpg, approval-01.jpg, approval-52.jpg, approval-safety.jpg, approval-clips.jpg, slot_review.html, flags.md, asset_ledger.md, loudness.md"""
import json, os, glob, re, subprocess, sys, math, html, collections
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "aa")
from people import PEOPLE
from picks import PK
O = "out/adult-actresses-then-vs-now"; ST = f"{O}/stills"
P = json.load(open("renders/adult-actresses.json", encoding="utf-8")); SM = {s["id"]: s for s in json.load(open(f"{O}/slot_map.json", encoding="utf-8"))}
L = json.load(open(f"{O}/image_ledger.json", encoding="utf-8")); CL = json.load(open(f"{O}/clips_cut.json")); PXU = json.load(open(f"{O}/px_used.json"))
try: FT = ImageFont.truetype("arial.ttf", 22); FS = ImageFont.truetype("arial.ttf", 16)
except Exception: FT = FS = ImageFont.load_default()
def grid(files, cols, tw, out, labels=None, title=None):
    ims = [Image.open(f).convert("RGB") for f in files]; th = int(tw * ims[0].height / ims[0].width) if ims else 10
    rows = math.ceil(len(ims) / cols); top = 40 if title else 0; lh = 24 if labels else 0
    o = Image.new("RGB", (cols * tw, top + rows * (th + lh)), "white"); d = ImageDraw.Draw(o)
    if title: d.text((10, 8), title, fill="black", font=FT)
    for i, im in enumerate(ims):
        x, y = (i % cols) * tw, top + (i // cols) * (th + lh); im.thumbnail((tw, th)); o.paste(im, (x, y))
        if labels: d.text((x + 4, y + th + 2), labels[i][:60], fill="black", font=FS)
    o.save(out, quality=85); return out
# 1. per-era ID card sheets (+01, 52)
for era in (1, 2, 3, 4):
    ps = [p for p in PEOPLE if p["era"] == era]
    grid([f"{ST}/id_{p['scene']:02d}.jpg" for p in ps], 3, 960, f"{O}/approval-era{era}.jpg",
         [f"{p['scene']:02d} #{p['n']} {p['name']} | {p['born']} | {p['age']}" for p in ps], f"ERA {era}: ID cards as rendered (check name / born / age vs the script)")
for sc in ("01", "52"):
    fs = sorted(glob.glob(f"{ST}/g_{sc}_*.jpg"), key=lambda f: int(f.rsplit("_", 1)[1][:-4]))
    grid(fs, 3, 960, f"{O}/approval-{sc}.jpg", [os.path.basename(f)[:-4] for f in fs], f"scene {sc}: cards as rendered")
# 2. safety sheet: every THEN/NOW photo + objects + S4 cards + clip crops (first frame)
people_imgs = sorted([k for k in L if re.search(r"/p\d\d_", k)]); objs = sorted([k for k in L if "/obj_" in k])
fr = []
for vid, m in CL.items():
    out = f"{O}/_f_{vid}.jpg"
    if not os.path.exists(out): subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", "public/" + m["file"], "-frames:v", "1", "-vf", "scale=480:-1", out])
    fr.append(out)
privs = sorted(glob.glob(f"{ST}/priv_*.jpg"))
files = people_imgs + objs + fr + privs
labs = [os.path.basename(f) for f in people_imgs + objs] + [f"clip {CL[v]['file'].split('/')[-1]}" for v in CL] + [os.path.basename(f) for f in privs]
grid(files, 10, 300, f"{O}/approval-safety.jpg", labs, "SAFETY (S1-S5): every THEN/NOW photo, every object image, a frame of every clip (crops baked), the S4 'living privately' cards")
# 3. clip scrub strips: 1 frame per second of every used range, with the line it is matched to
strips = []
slot_by_file = collections.defaultdict(list)
for s in P["slots"]:
    if s.get("file") or s.get("clips"):
        for f in [s.get("file")] + [c["file"] for c in s.get("clips", [])]:
            if f: slot_by_file[f].append(s["id"])
for vid, m in sorted(CL.items(), key=lambda kv: kv[1]["file"]):
    tmp = f"{O}/_s_{vid}_%02d.jpg"
    for f in glob.glob(tmp.replace("%02d", "*")): os.remove(f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "public/" + m["file"], "-vf", "fps=1,scale=240:-1", tmp.replace("%02d", "%02d")])
    fs = sorted(glob.glob(tmp.replace("%02d", "*")))
    line = " / ".join(SM[i]["words"][:90] for i in slot_by_file.get(m["file"], [])[:2] if i in SM)
    row = Image.new("RGB", (240 * 8 + 10, 135 + 44), "white"); d = ImageDraw.Draw(row)
    d.text((4, 2), f"{m['file'].split('/')[-1]}  src {vid} {m['src_in']:.1f}-{m['src_out']:.1f}s (+0.5 s handles)  {m['note']}", fill="black", font=FS)
    d.text((4, 20), f"line: {line}"[:200], fill=(60, 60, 60), font=FS)
    for i, f in enumerate(fs[:8]): row.paste(Image.open(f), (i * 240, 44))
    strips.append(row)
    for f in fs: os.remove(f)
H = sum(r.height for r in strips); o = Image.new("RGB", (strips[0].width, H), "white"); y = 0
for r in strips: o.paste(r, (0, y)); y += r.height
o.save(f"{O}/approval-clips.jpg", quality=82)
for f in glob.glob(f"{O}/_f_*.jpg"): os.remove(f)
# 4. slot review html + score
LIT = ("law_library", "bar_exam", "courtroom", "wine_", "vineyard", "radio_", "ballot_box", "piano", "clinic_lab", "campus_walk", "lecture_hall",
       "painting_brush", "dj_decks", "city_toronto", "city_chicago", "gaming", "streaming_setup", "trophy", "podcast_studio", "typing", "punk_show", "church")
rows, scores = [], []
os.makedirs(f"{O}/review_frames", exist_ok=True)
for s in P["slots"]:
    sm = SM.get(s["id"], {}); f = s.get("file") or ""
    if s["kind"] == "black": sc = 2
    elif s["kind"] == "video" and f.startswith("stock/"): sc = 2 if any(k in f for k in LIT) else 1
    else: sc = 2
    scores.append(sc)
    thumbs = []
    if s["kind"] == "photo": thumbs = ["../../public/" + f]
    elif s["kind"] == "video":
        for k, t in enumerate((0.3, 0.5, 0.8)):
            out = f"{O}/review_frames/{s['id']}_{k}.jpg"
            if not os.path.exists(out): subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(s.get('handleF', 0) + s['durF'] * t) / 30:.2f}", "-i", "public/" + f, "-frames:v", "1", "-vf", "scale=200:-1", out])
            thumbs.append(f"review_frames/{s['id']}_{k}.jpg")
    else:
        st = [x for x in glob.glob(f"{ST}/*.jpg") if (f"_{s['scene']:02d}_{s.get('g')}_" in x) or (s.get("g") == "idcard" and x.endswith(f"id_{s['scene']:02d}.jpg"))]
        thumbs = [os.path.relpath(st[0], O).replace(os.sep, "/")] if st else []
    t0 = s["startF"] / 30
    rows.append(f"<tr><td>{s['id']}<br>{int(t0//60)}:{t0%60:05.2f}<br>{s['durF']/30:.1f}s</td><td>{s['scene']:02d}</td><td>{html.escape(sm.get('words',''))}</td>"
                f"<td>{''.join(f'<img src=\"{html.escape(t)}\" height=90>' for t in thumbs)}<br><small>{html.escape(s['kind'])} {html.escape(s.get('g','') or os.path.basename(f))}</small></td>"
                f"<td>{html.escape(s.get('anchor',''))}</td><td class=s{sc}>{sc}</td></tr>")
pct = 100 * scores.count(2) / len(scores); zeros = scores.count(0)
open(f"{O}/slot_review.html", "w", encoding="utf-8").write(
    "<html><head><meta charset=utf-8><style>body{font-family:sans-serif;font-size:13px}td{border-bottom:1px solid #ccc;vertical-align:top;padding:4px}.s2{background:#cfc}.s1{background:#ffc}.s0{background:#fcc}</style></head><body>"
    f"<h2>Slot review: {len(scores)} slots, {pct:.1f}% scored 2, {zeros} zeros</h2><table><tr><th>slot</th><th>sc</th><th>narration</th><th>asset</th><th>anchor/query</th><th>score</th></tr>"
    + "\n".join(rows) + "</table></body></html>")
# 5/6. flags + ledger
flags = []
for k, v in L.items():
    if v.get("note") and re.search(r"BORDERLINE|flagged|REQUIRED|small|upscaled|era", v["note"], re.I): flags.append(f"| {os.path.basename(k)} | {v['note']} |")
    if v.get("size") and min(v["size"]) <= 905 and v.get("file_url") and "/thumb/" in (v["file_url"] or ""): flags.append(f"| {os.path.basename(k)} | small source (thumbnail), upscaled to 900 px |")
for vid, m in CL.items():
    if "BORDERLINE" in m["note"]: flags.append(f"| clip {m['file']} | {m['note']} |")
uses = collections.defaultdict(set)
for s in P["slots"]:
    for f in [s.get("file")] + [c["file"] for c in s.get("clips", [])] + ([s.get("then"), s.get("now")] if s.get("g") == "idcard" else []):
        if f: uses[f].add(s["scene"])
dups = {f: sorted(v) for f, v in uses.items() if len(v - {1, 52}) > 1}
open(f"{O}/asset_ledger.md", "w", encoding="utf-8").write("# Asset ledger\n\n" + f"Duplicates outside R7 exceptions (THEN/NOW inside one entry, 01/52 montage): **{len(dups)}** {dups}\n\n| file | scenes |\n|---|---|\n"
    + "\n".join(f"| {f} | {', '.join(map(str, sorted(v)))} |" for f, v in sorted(uses.items())) + "\n")
from clips import DROPPED
open(f"{O}/flags.md", "w", encoding="utf-8").write("# Auto-flag list\n\n| asset | reason |\n|---|---|\n" + "\n".join(flags) +
    "\n\n# Clips dropped\n\n| id | reason |\n|---|---|\n" + "\n".join(f"| {k} | {v} |" for k, v in DROPPED.items()) + "\n")
abst = sum(s["durF"] for s, c in zip(P["slots"], scores) if c == 1) / P["totalF"] * 100
print(f"abstract {abst:.1f}% of runtime"); print(f"slots {len(scores)}  score2 {pct:.1f}%  zeros {zeros}  dups {len(dups)}  flags {len(flags)}")
