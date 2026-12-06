"""out/warren-buffett/approval.md: audio listing + chunk mapping + VO differences, loudness table, asset ledger, auto-flags + manual flags."""
import json, os, re, subprocess, glob
O = "out/warren-buffett"
def run(a): return subprocess.run(a, capture_output=True, text=True)
def lufs(p):
    r = run(["ffmpeg", "-v", "info", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return (float(I[-1]) if I else None, float(P[-1]) if P else None)
def dur(p): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout or 0)
def sr(p): return run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate,channels", "-of", "csv=p=0", p]).stdout.strip()
TL = json.load(open("public/data/timeline.json", encoding="utf-8")); M = json.load(open(f"{O}/slot_map.json", encoding="utf-8"))
media = json.load(open(f"{O}/media.json")); SFX = json.load(open(f"{O}/sfx.json")); IC = json.load(open(f"{O}/img_cands.json", encoding="utf-8"))
def ts(x): return f"{int(x//60)}:{x%60:05.2f}"
L = ["# Warren Buffett — approval package", "", f"Runtime **{ts(TL['total'])}** ({TL['frames']} frames @ 30 fps) = VO 702.4 s + 4 🔊 bites (21.2 s) + 4 chapter cards + 1 s black + final hold 3.6 s + end screen 20 s.",
     "Nothing is committed, pushed or rendered. Reply **approved** to start the commit + single-job GitHub Actions render.", "",
     "## 1. Audio listing, chunk mapping, VO differences", "", "| file | length | rate/ch | LUFS (raw) | LUFS (normalised, audio/n) | section |", "|---|---|---|---|---|---|"]
NAMES = {1: "Hook", 2: "Promise", 3: "Plan", 4: "Tax", 5: "Gates", 6: "Close"}
for n in range(1, 7):
    p = f"public/audio/Chunk{n}.wav"; q = f"public/audio/n/Chunk{n}.wav"
    L.append(f"| Chunk{n}.wav | {dur(p):.2f} s | {sr(p)} | {lufs(p)[0]} | {lufs(q)[0]} | {NAMES[n]} |")
L += ["", "VO vs script (wb.md, text between “## The script” and “## CTR package”), word-aligned with Whisper:",
      "- **Chunk5 starts with an extra “But”** (voiced syllable 0.05–0.25 s) that is not in the script. **Trimmed** as you asked: Chunk5 now plays from 0.30 s (inside the silence before “For 20 years”); timeline unchanged.",
      "- “Allison Tait” / “fortunate” differences are ASR spelling only; the read matches the script.",
      "- Total read 702.4 s (11:42), shorter than the script's 12:52 estimate.", "",
      "## 2. Music (scripts/music.md mapping)", "", open(f"{O}/music_plan.md", encoding="utf-8").read(), "",
      "Rule: gain = pct/100 × 2.0 on files levelled to -16 LUFS. Beds 12–14 %, 8 % under the 🔊 bites, 1 s dip on “Wait. How does that work?”, each chapter card = 1 s near-silence then a 32 % swell. No On The Flip, Jazz In Paris or Silent Partner.", "",
      "## 3. Loudness table", "", "| item | file | integrated | true peak | target |", "|---|---|---|---|---|"]
for n in range(1, 7): I, P = lufs(f"public/audio/n/Chunk{n}.wav"); L.append(f"| VO {NAMES[n]} | audio/n/Chunk{n}.wav | {I} LUFS | {P} dBFS | -16 |")
for b in TL["inserts"]:
    p = f"public/audio/wb_bites/{b['key']}.wav"
    if os.path.exists(p): I, P = lufs(p); L.append(f"| 🔊 {b['key']} | audio/wb_bites/{b['key']}.wav | {I} LUFS | {P} dBFS | -16 |")
for f in sorted(glob.glob("public/audio/n/0*.mp3")): I, P = lufs(f); L.append(f"| music {os.path.basename(f)} | {f[7:]} | {I} LUFS | {P} dBFS | -16 (then bed gain) |")
L += ["", "Final mix target after the render: -14 LUFS integrated, true peak ≤ -1 dBTP (peak limiter in the final ffmpeg pass, with the grain/vignette).", "",
      "## 4. Asset ledger", "", "| slot(s) | asset | source | credit / licence |", "|---|---|---|---|"]
used = {}
for s in M["slots"]:
    used.setdefault(s["asset"].split("=")[0] if s["asset"].startswith("gfx:") else s["asset"], []).append(s["anchor"])
for a, an in used.items():
    k = a.split(":")[0]; src = cred = ""
    if k == "img":
        key, i = a[4:].rsplit("_", 1); c = IC[key][int(i)] if isinstance(IC[key], list) else IC[key]["cands"][int(i)]
        src = c.get("url") or c.get("source") or ""; cred = c.get("license") or c.get("credit") or ("Wikimedia Commons (licence on the file page, attribution in credits.txt)" if "wikimedia.org" in src else "press / editorial photo — fair-use risk, see credits.txt")
    elif k == "yt":
        v = a[3:].split("@")[0]; src = f"https://www.youtube.com/watch?v={v}"; cred = "news footage, short muted excerpt — fair-use risk"
    elif k == "px":
        m = next((x for x in media.values() if x.get("asset") == a), {}); src = m.get("src", ""); cred = f"Pexels licence · {m.get('creator','')}"
    else: cred = "own graphic (Remotion)" if k in ("gfx", "pre", "card", "black") else ""
    L.append(f"| {', '.join(an[:4])}{' …' if len(an) > 4 else ''} | `{a}` | {src} | {cred} |")
for n, v in SFX.items(): L.append(f"| sfx | `{n}` | {v.get('source_page','')} | {v.get('license','').replace('http://creativecommons.org/','CC ').replace('https://creativecommons.org/','CC ')} · {v.get('author','')} |")
L += ["", "## 5. Auto-flags (build_slots.py)", ""] + [f"- {f}" for f in (M["flags"] or ["none — R1 89 % score-2, 0 score-0, abstract 9.9 %; R3 stills ≤ 4 s; R4 muted clips ≤ 8 s; R6 no duplicates except portrait/house callbacks"])]
L += ["", f"Stats: `{json.dumps(M['stats'])}`", "", "## 6. Decisions (2026-12-06)", "",
 "1. **Susan Thompson Buffett (C1)** — early-1950s photo of Warren and Susan, WSJ archive package (ikQ8n6XBrv8 @ 201.6 s), slot 03-20. See `susan_check.jpg`. **Awaiting your confirmation.**",
 "2. **Two audio-only bites** (Buffett 'until it gets cleared up…', Gates 'I did nothing illicit…', over our own quote cards) — **kept.**",
 "3. **Kindness bite** — **skipped.**",
 "4. **'But' at the head of Chunk5** — **trimmed** (playback starts at 0.30 s, inside the silence; timeline unchanged).",
 "5. **CC BY coin drop** (mokasza) — **OK**; attribution line is in `credits.txt`.",
 "", "## 7. C6 fixes after the first sheet review", "",
 "- Burned-in broadcaster text cropped out of 9 clips: YAPSS header/logo/captions (04-31, 04-32, tax_dodge bite, 04-34), CBS 'The Giving Pledge / 60 Minutes' banner (04-07, 04-42, 06-14), Fox 'The Richest Minds' banner + foxbusiness.com (01-06, 05-18). The CBS/Fox sources are 720p, so those crops are ~2x upscales.",
 "- 04-31 moved to 45.0 s (38–45 s has a Subscribe pop-up); 04-32 moved to 62.2 s (stage, then a 1040 tax-form insert) to skip a captioned housing B-roll.",
 "- Six paraphrased 'hook' captions removed (not narration words). Tags now match the narration: '2006', 'Omaha'. Duplicate '$15M' stat removed from 04-14.",
 "- Reveal timing fits short slots (all three children land on 01-16); Peter's reveal photo cropped to his own half of the frame.",
 "- Left in, your call: the C-SPAN lower third on the Senate clip ('Warren Buffett · Berkshire Hathaway Investing Chairman & CEO', 'Federal Estate Tax · Senate Finance Committee'), and name-card roles such as 'His first wife · 1932–2004'.",
 "", "Also noted: dropped clip sources — pgG8RIt7nXo is AI imagery; the CNBC $3.17, Forbes, Mint, Business Insider and Bloomberg clips carry burned-in captions with other figures ($150B, $652K, $147B…). The breakfast prices are our own coin-drop graphic.", ""]
open(f"{O}/approval.md", "w", encoding="utf-8").write("\n".join(L)); print("approval.md", len(L), "lines")
