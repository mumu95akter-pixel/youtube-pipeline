"""Review package: out/adult-stars-part2/{asset_ledger.md, flags.md, slot_review.html}. Only assets the timeline actually uses are listed."""
import json, os, html, glob, collections
O = "out/adult-stars-part2"
R = json.load(open("renders/adult-stars-part2.json", encoding="utf-8"))
SM = json.load(open(f"{O}/slot_map.json", encoding="utf-8"))
IMG = json.load(open(f"{O}/image_ledger.json", encoding="utf-8"))
PX = json.load(open(f"{O}/px_used.json", encoding="utf-8"))
CC = json.load(open(f"{O}/clips_cut.json", encoding="utf-8"))
CM = json.load(open(f"{O}/clips_meta.json", encoding="utf-8"))
blob = json.dumps(R)
used = lambda f: f in blob
tc = lambda s: f"{int(s // 60)}:{s % 60:05.2f}"

MUSIC = [  # track, artist, official source, length, where used
    ("Operatic 3", "Vibe Mountain", "Vibe Mountain - Topic", "https://www.youtube.com/watch?v=CO6gpC4het8", "3:14", "scene 01 + close"),
    ("Jane Street", "TrackTribe", "TrackTribe (artist channel)", "https://www.youtube.com/watch?v=aGp5Zjg89yA", "3:22", "Era 1"),
    ("Tropic Fuse", "French Fuse", "French Fuse (artist channel)", "https://www.youtube.com/watch?v=ARumlFDJ6V8", "1:49", "Era 2 + Era 3 (restart; Jazzy Abstract Beat not available)"),
    ("Venetian", "Density & Time", "Density & Time - Topic", "https://www.youtube.com/watch?v=HdBUiYhWnLw", "3:01", "Era 4"),
    ("Breakfast Alone", "The Whole Other", "The Whole Other - Topic", "https://www.youtube.com/watch?v=nyQIORe_gBo", "3:19", "scenes 50-52"),
    ("Happy Haunts", "Aaron Kenny", "Aaron Kenny (artist channel)", "https://www.youtube.com/watch?v=khNJsrl6GMk", "2:08", "5 stings (backup; Cats Searching for the Truth not available)"),
]

# ---------- asset ledger ----------
L = ["# Asset ledger — 50 More Adult Film Stars (Part 2)", "", "Only assets used in renders/adult-stars-part2.json.", ""]
imgs = [(k, v) for k, v in IMG.items() if used(k.replace("public/", ""))]
L += [f"## Photos ({len(imgs)})", "", "| file | scene | role | source page | licence / artist | note |", "|---|---|---|---|---|---|"]
for k, v in sorted(imgs, key=lambda x: (x[1].get("scene", 0), x[0])):
    lic = " / ".join(filter(None, [v.get("lic"), v.get("artist")])) or "-"
    src = v.get("src") or v.get("file_url") or "-"
    L.append(f"| {os.path.basename(k)} | {v.get('scene')} | {v.get('role')} | {src} | {lic} | {v.get('note', '')} |")
px = [(k, v) for k, v in PX.items() if used(v["file"])]
L += ["", f"## Pexels stock ({len(px)}, Pexels licence, ≤10 s each)", "", "| file | scene | Pexels page | creator |", "|---|---|---|---|"]
for k, v in sorted(px, key=lambda x: (x[1]["scene"], x[0])):
    L.append(f"| {os.path.basename(v['file'])} | {v['scene']} | {v['src']} | [{v['creator']}]({v['creator_url']}) |")
cl = [(k, v) for k, v in CC.items() if used(v["file"])]
L += ["", f"## News / interview / trailer clips ({len(cl)}, fair-use commentary excerpts)", "",
      "| file | scene | sec | channel | source | in-out (s) | title |", "|---|---|---|---|---|---|---|"]
for k, v in sorted(cl, key=lambda x: (x[1]["scene"], x[0])):
    L.append(f"| {os.path.basename(v['file'])} | {v['scene']} | {v['dur']:.1f} | {v['channel']} | {v['url']} | {v['src_in']:.1f}-{v['src_out']:.1f} | {(v.get('title') or '-').replace('|', '/')} |")
L += ["", "## Music (YouTube Audio Library tracks, official uploads only)", "", "| track | artist | downloaded from | length | used for |", "|---|---|---|---|---|"]
for t, a, ch, u, ln, w in MUSIC:
    L.append(f"| {t} | {a} | {ch}: {u} | {ln} | {w} |")
L += ["", "Credit line: 🎵 MUSIC: YouTube Audio Library (none of these tracks needs attribution — re-check in YouTube Studio's Audio Library before upload).",
      "", "## Voiceover", "", "Your recorded VO (public/audio/vo/), loudnormed to -16 LUFS in public/audio/vo_norm/. Scene 04 and 07 edits are listed in public/data/vo_check.md (originals in out/adult-stars-part2/vo_backup/)."]
open(f"{O}/asset_ledger.md", "w", encoding="utf-8").write("\n".join(L) + "\n")

# ---------- flags ----------
lowres = []
for k, v in cl:
    win = k
    for vid, m in CM.items():
        if win in (m.get("windows") or {}):
            h = int(m.get("height") or 0)
            if h and h < 720: lowres.append((v["scene"], os.path.basename(v["file"]), h, m["channel"]))
long_slots = [s for s in SM if s["sec"] > 8.0 and s["kind"] == "photo"]
F = ["# Flags for your review", "",
     "Things I could not fully resolve, or that are a judgement call. Everything else on the contact sheets passed my S1–S7 check.", "",
     "## Missing / substituted",
     "- **Jill Kelly (17) and Monica Mattos (34)**: no usable verified photo, so they get a name-only ID card plus a 🔒 card. Never a legal name for Monica Mattos.",
     "- **Music**: *Jazzy Abstract Beat* and *Cats Searching for the Truth* have no official upload (artist or Audio Library). Era 3 restarts **Tropic Fuse**, and the stings use the backup **Happy Haunts**. If you'd rather drop the two from Studio's Audio Library into public/audio/, I'll remix.",
     "", "## Photos taken from video frames (no clean still found)",
     "- Zara Whites THEN (12), Celia Blanco THEN, Crissy Moran NOW, Jenna Presley NOW are frames from interview/news clips, so they're softer than the other photos.",
     "", "## Judgement calls on S1 (please look)",
     "- **41 Siri Dahl**: powerlifting deadlift clip (gym shorts/sports top), 20:51. It's athletic, not suggestive, but check it.",
     "- **32 Clara Morgane**: Dancing with the Stars costume (sequinned dress), 16:40-16:43.",
     "- **50 Kendra Sunderland**: NOW photo is a tight head-tilt portrait, face only. Check that it reads as neutral enough.",
     "- **Vicky Vette**: her photo is tightly cropped to stay SFW. Check the framing.",
     "- **48 Yua Mikami**: the Honey Popcorn music-video clip is also in the cold open (scene 01), so it appears twice on purpose: a teaser, then the real beat.",
     "", "## Cut lines kept in the audio (your decision; S6 applied)",
     "- 06 London Olympics, 07 King Kong, 42 Cannes / Venus in Eros, 45 Still Fabulous, 47 Love Bomb, 48 Taiwanese cheerleader: all spoken, none shown. These beats use neutral footage or a photo of the person, with no Olympics, film or league visuals or text.",
     "", "## Fixed in this pass (from my sheet review)",
     "- 02 Spelvin THEN re-cropped (was cutting at the nose); autograph still kept out of frame.",
     "- 06 Lahaie radio clip trimmed to 4 s (a screen with explicit shop text appeared later) — S7.",
     "- 18 Very Bad Things beat now uses the poster; 19 Henger talent-show wide shot removed (possible family member in shot) — S4.",
     "- 22 courthouse stock removed (it was the US Supreme Court for a French case).",
     "- 23 talk-show clip re-cropped to remove a child in the audience — S4.",
     "- 24 CNN time-bug cropped out.",
     "- 27 'superhero cape' stock removed (all candidates were children or unrelated).",
     "- 45 magazine stock replaced by a text card (covers were possibly suggestive) — S1.",
     "- 48 fashion-studio stock swapped (a child walked into frame) — S4.",
     "- 50 'Oregon State' stock was actually signed *University of Sussex*; 51 'Duke chapel' stock was actually Glasgow / a Korean campus. Both are now text cards.",
     "- Age count-up showed 'Late 6s' for 'Late 50s'; it now counts only plain numbers. The scene 01 map text is bigger and brighter.",
     "- Photos no longer alternate THEN/NOW inside one long beat (a NOW photo was showing over THEN narration).",
     ]
if lowres:
    F += ["", "## Low-resolution sources (< 720p, upscaled)"] + [f"- {sc} {f}: {h}p ({ch})" for sc, f, h, ch in sorted(set(lowres))]
if long_slots:
    F += ["", "## Longest photo holds (Ken Burns 1.00→1.05)"] + [f"- {s['id']} scene {s['scene']:02d}: {s['sec']:.1f} s {s['asset']}" for s in long_slots]
open(f"{O}/flags.md", "w", encoding="utf-8").write("\n".join(F) + "\n")

# ---------- slot_review.html ----------
SF = json.load(open(f"{O}/still_frames.json"))
stills = sorted((f, n) for n, f in SF.items())
H = ["<!DOCTYPE html><html><head><meta charset='utf-8'><title>AS2 slot review</title><style>",
     "body{background:#111;color:#ddd;font:14px system-ui;margin:20px}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #333;padding:6px;vertical-align:top}",
     "th{position:sticky;top:0;background:#222}img{width:240px;display:block}.k{color:#8cf}.s1{background:#2a2000}h2{color:#fc6;margin-top:30px}.w{max-width:520px}</style></head><body>",
     f"<h1>50 More Adult Film Stars — Part 2: slot review</h1><p>{len(SM)} slots, {R['totalFrames'] if 'totalFrames' in R else 49043} frames @30 fps. Thumbnail = first contact-sheet still inside the slot. Yellow rows = score below 2 (fallback visual).</p>"]
cur = None
for s in SM:
    if s["scene"] != cur:
        if cur is not None: H.append("</table>")
        cur = s["scene"]; H.append(f"<h2>Scene {cur:02d}</h2><table><tr><th>slot</th><th>time</th><th>sec</th><th>kind</th><th>asset</th><th>spoken</th><th>frame</th></tr>")
    th = next((n for f, n in stills if s["startF"] <= f < s["endF"]), None)
    im = f"<img src='stills/{th}.jpg' loading='lazy'>" if th else ""
    H.append(f"<tr class='{'s1' if s['score'] < 2 else ''}'><td>{s['id']}</td><td>{tc(s['startF'] / 30)}</td><td>{s['sec']:.1f}</td><td class='k'>{s['kind']}</td>"
             f"<td>{html.escape(str(s['asset']))}</td><td class='w'>{html.escape(s['words'])}</td><td>{im}</td></tr>")
H.append("</table></body></html>")
open(f"{O}/slot_review.html", "w", encoding="utf-8").write("\n".join(H))
print("ledger: photos", len(imgs), "stock", len(px), "clips", len(cl), "| flags lowres", len(lowres), "| slots", len(SM))
