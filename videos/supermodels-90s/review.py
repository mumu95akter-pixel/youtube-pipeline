"""Review package: out/supermodels-90s/{asset_ledger.md, flags.md, loudness.md, slot_review.html}. Only assets the timeline actually uses are listed."""
import json, os, html, glob, collections, re, subprocess
O = "out/supermodels-90s"
R = json.load(open("renders/supermodels-90s.json", encoding="utf-8"))
SM = json.load(open(f"{O}/slot_map.json", encoding="utf-8"))
IMG = json.load(open(f"{O}/image_ledger.json", encoding="utf-8"))
PX = json.load(open(f"{O}/px_used.json", encoding="utf-8"))
CC = json.load(open(f"{O}/clips_cut.json", encoding="utf-8"))
CM = json.load(open(f"{O}/clips_meta.json", encoding="utf-8"))
blob = json.dumps(R)
used = lambda f: f in blob
tc = lambda s: f"{int(s // 60)}:{s % 60:05.2f}"

MUSIC = [  # Kevin MacLeod (incompetech.com), CC BY 4.0 — files supplied by the user in public/audio/
    ("Funkorama", "scene 01 (cold open)"), ("Bossa Antigua", "Era 1, scenes 02-13"), ("Cool Vibes", "Era 2, scenes 14-25"),
    ("Gymnopedie No 1", "soft moments: scenes 17, 21, 42"), ("Wallpaper", "Era 3, scenes 26-40"),
    ("Local Forecast - Elevator", "Era 4, scenes 41-51"), ("Clean Soul", "scene 52 (close)")]

# ---------- asset ledger ----------
L = ["# Asset ledger — 50 Forgotten 90s Supermodels: Where Are They Now?", "", "Only assets used in renders/supermodels-90s.json.", ""]
imgs = [(k, v) for k, v in IMG.items() if used(k.replace("public/", "")) or used(k.replace("public/images/sm90/", "grid/").replace("_then", "").replace("_now", ""))]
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
L += ["", f"## News / interview / trailer clips ({len(cl)}, short commentary excerpts, muted)", "",
      "| file | scene | sec | channel | source | in-out (s) | title |", "|---|---|---|---|---|---|---|"]
for k, v in sorted(cl, key=lambda x: (x[1]["scene"], x[0])):
    L.append(f"| {os.path.basename(v['file'])} | {v['scene']} | {v['dur']:.1f} | {v['channel']} | {v['url']} | {v['src_in']:.1f}-{v['src_out']:.1f} | {(v.get('title') or '-').replace('|', '/')} |")
L += ["", "## Music (Kevin MacLeod, incompetech.com, CC BY 4.0)", "", "| track | used for |", "|---|---|"] + [f"| {t} | {w} |" for t, w in MUSIC]
L += ["", "### Credit block (paste into the YouTube description)", "", "```", "🎵 MUSIC"]
for t, _ in MUSIC: L += [f'"{t}" Kevin MacLeod (incompetech.com)']
L += ["Licensed under Creative Commons: By Attribution 4.0 License", "http://creativecommons.org/licenses/by/4.0/", "```",
      "", "## Voiceover", "", "Your recorded VO: v2.wav for 49 scenes, v1.wav for scenes 08, 36 and 40 (your decision, loudness-matched). Cut per scene to public/audio/vo/, loudnormed to -16 LUFS in public/audio/vo_norm/. Details: public/data/vo_check_final.md."]
open(f"{O}/asset_ledger.md", "w", encoding="utf-8").write("\n".join(L) + "\n")

# ---------- flags ----------
long_slots = [s for s in SM if s["sec"] > 8.0 and s["kind"] == "photo"]
num_short = [s for s in SM if s["asset"] == "number" and s["sec"] < 1.0]
mood = sum(s["sec"] for s in SM if s["score"] < 2); tot = sum(s["sec"] for s in SM)
F = ["# Flags for your review", "",
     "Things I could not fully resolve, or that are a judgement call. Everything else on the contact sheets passed my S1–S8 check.", "",
     "## Voiceover",
     "- **scene_41**: the era-4 line *and* its teaser (\"The yacht race is the very last one.\") were not recorded. As you asked, \"ERA 4 · The late-90s breakouts\" shows as a 2.0 s card in the pause before scene_41 (with the music swell). Because the teaser isn't spoken, there is **no blurred payoff tile** for the yacht race (eras 2 and 3 have one; era 1 has no teaser in the script).",
     "- Scenes 08, 36, 40 come from v1.wav (your decision), loudness-matched to their neighbours.",
     "", "## Missing / substituted",
     "- **39 Honor Fraser**: no verified 1990s photo, so the THEN panel is a name panel.",
     "- **38 → 40 mini-loop** (\"Her co-host is two numbers away\"): no clean House of Style footage was found, so it's a text card \"MTV · House of Style\" in 38; 40 opens on her THEN photo. No shared-shoot frame.",
     "- **43 Milla Jovovich**: the second Leeloo trailer shot (leeloo_a) ran into a black frame, so it was dropped. \"Today, she's an action hero\" uses her NOW photo, and \"in 2025 alone\" is a text card.",
     "- **24 Rachel Hunter**: I'm a Celebrity is a text card only (no show footage). Her birth card has no birthplace (\"Born September 1969\", as the brief says).",
     "- **clips.md**: the scene_23 Rachel Hunter entry belongs to scene_24. I used it there.",
     "", "## THEN photos that aren't from the 1990s (best clothed photo found)",
     "- Moynahan (2016), Murdoch (2011), Sims (2008), Hinze (2012), Kidd (2008), Christensen (2008). All clothed red carpet/runway; they read as earlier than the NOW photo, but not as 90s.",
     "", "## Sources to check",
     "- **38 McQueen spring/summer 1999** (Shalom Harlow, spray-paint robots) is from CoutureDaily, **not an official upload** (no official copy found).",
     "- **08 Porizkova**: the *No Filter* book cover (head-and-shoulders portrait, bare shoulders) is on screen ~6 s. I read it as a neutral portrait; say if you want a text card instead (S1).",
     "- **14 Jenny Shimizu**: the THEN photo is 2000s-looking (same era as NOW), the best clothed photo found.",
     "- **04 Emme**: the THEN photo looks recent (best clothed photo found).",
     "- **09 Veronica Webb**: please confirm the NOW photo is her.",
     "- Most THEN/NOW photos are editorial web photos (news, magazines), not Commons-licensed. The source page for each is in asset_ledger.md.",
     "", "## Cleaned up in this pass",
     "- 03 GMA: only the Kathy Ireland close-ups are used. The anchor, the wide three-shot and the lower-third/GMA bug are cut out.",
     "- 16: the AP 'Bruni in a gown' clip was too low-res (smeared), so \"First Lady of France 2008–2012\" is a text card. 01: magazine stock with a possibly revealing cover was swapped; the static-TV stock that faded to black was swapped.",
     "- 16 AP Archive: the AP bug and pillarbox are cropped out. The 34 Star Trek trailer has the Paramount+ bug cropped. The 48 INA clip has the ina.fr bug and end credits cut. The 50 Top Gear clip has the BBC bug cropped.",
     "- 50 Top Gear: the board close-up showed Jodie Kidd in a bikini-like halter top, so it was removed (S1); that line is now a text card.",
     "- 48 INA Marianne clips: the pillarbox bar on the left is cropped out.",
     "- 12 Fuentes NOW photo and 22 Irwin THEN photo: the Getty and MagazineCanteen.com watermarks are cropped out.",
     "- 47 Maran THEN photo: cropped to head and shoulders (the dress had a deep chest cutout, S1).",
     "- 33 runway stock: the model in an open jacket was swapped (S1); the stock with a shirtless man was rejected too. 17 candle stock that went near-black and 45 handbag stock that was blank grey fabric were swapped.",
     "- The Sarkozy case and the Ireland lawsuit appear as text cards only (S7). Music videos, \"Hello boys\", SI and Pirelli appear as neutral text cards only (S1/S3).",
     "- 28 Yasmeen Ghauri: THEN photo + \"NOW: living privately\" (S8). No recent photo, no family.",
     "", "## Template notes",
     "- The entry template is a single live Remotion component (number beat, THEN|NOW birth card, NOW badge, top-left label, n / 50 bar), not pre-rendered alpha MP4s. It renders fast enough that the pre-render wasn't needed.",
     f"- Number beats under 1 s (the name follows straight away): " + ", ".join(f"scene {s['scene']:02d} {s['sec']:.1f}s" for s in num_short),
     f"- B1: {100 * (tot - mood) / tot:.1f}% of runtime is score 2 (literal). The score-1 mood stock covers {mood:.0f} s.",
     "- No clip-audio bites are used (all clips are muted), so no song named in the script is ever heard.",
     "", "## Before upload",
     "- **Publish before December 18**: scene 34 says Avengers: Doomsday is \"the biggest movie of the month\".",
     "- Upload **UNLISTED** first, then check. The music credit block is in asset_ledger.md and credits.txt.",
     ]
if long_slots:
    F += ["", "## Longest photo holds (Ken Burns 1.00→1.05)"] + [f"- {s['id']} scene {s['scene']:02d}: {s['sec']:.1f} s {s['asset']}" for s in long_slots]
open(f"{O}/flags.md", "w", encoding="utf-8").write("\n".join(F) + "\n")

# ---------- loudness ----------
r = subprocess.run(["ffmpeg", "-nostats", "-i", "public/audio/sm90_mix.m4a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
summ = r[r.rfind("Summary:"):]
g = lambda k: (re.search(k + r":\s+(-?[\d.]+)", summ) or [None, "?"])[1]
LD = ["# Loudness", "", "## Final mix (public/audio/sm90_mix.m4a, the audio the render muxes)", "", "| integrated LUFS | LRA LU | true peak dBTP | target |", "|---|---|---|---|",
      f"| {g('I')} | {g('LRA')} | {g('Peak')} | -16 LUFS VO, beds -28 to -30, peak under -1 |", "",
      open("public/data/music_plan.md", encoding="utf-8").read().split("## Log")[0].replace("# Music plan (as built)", "## Music plan (as built)"), "",
      open("public/data/vo_loudness.md", encoding="utf-8").read().replace("# VO loudness", "## VO loudness")]
open(f"{O}/loudness.md", "w", encoding="utf-8").write("\n".join(LD) + "\n")

# ---------- slot_review.html ----------
SF = json.load(open(f"{O}/still_frames.json"))
stills = sorted((f, n) for n, f in SF.items())
H = ["<!DOCTYPE html><html><head><meta charset='utf-8'><title>SM90 slot review</title><style>",
     "body{background:#111;color:#ddd;font:14px system-ui;margin:20px}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #333;padding:6px;vertical-align:top}",
     "th{position:sticky;top:0;background:#222}img{width:240px;display:block}.k{color:#8cf}.s1{background:#2a2000}h2{color:#fc6;margin-top:30px}.w{max-width:520px}</style></head><body>",
     f"<h1>50 Forgotten 90s Supermodels: slot review</h1><p>{len(SM)} slots, {R['totalF']} frames @30 fps ({R['totalF'] / 1800:.1f} min). Thumbnail = first contact-sheet still inside the slot. Yellow rows = score below 2 (fallback visual).</p>"]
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
print("ledger: photos", len(imgs), "stock", len(px), "clips", len(cl), "| slots", len(SM), "| mix", g("I"), "LUFS", g("Peak"), "dBTP")
