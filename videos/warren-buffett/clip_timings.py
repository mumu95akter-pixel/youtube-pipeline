"""R5: every clips.md time was a guess; each clip was transcribed (faster-whisper small.en, full audio) and frame-scrubbed.
-> out/warren-buffett/clip_timings.md (decision, real in/outs used, bites with word times, no-go ranges)."""
import json, re
O = "out/warren-buffett"
meta = json.load(open(f"{O}/clipmeta.json", encoding="utf-8")); slots = json.load(open(f"{O}/slot_map.json", encoding="utf-8"))["slots"]
TL = json.load(open("public/data/timeline.json", encoding="utf-8"))
clips_md = open("scripts/clips.md", encoding="utf-8").read()
guess = {m.group(1): m.group(2) for m in re.finditer(r"\[CLIP: https://www\.youtube\.com/(?:watch\?v=|shorts/)([\w-]+) ([\d.]+-[\d.]+)\]", clips_md)}
N = {
 "SzsiPXLwCBI": "USED 🔊. Annual meeting May 1, 2010 (YAPSS re-upload, captions burned in = his own words). Whisper: 'If you want to give away all of your money, it's a terrific tax dodge.' 58.46–61.90. Also 'unused carry forward of something over $7 billion' 63.7–76.2 (muted picture used under the $7B line). Every slot cropped (media BOX) to remove the YAPSS header/logo and burned captions; 38–45 s has a Subscribe pop-up and 50–54 s a captioned housing B-roll, both avoided.",
 "7NCpOfswLmk": "USED 🔊. C-SPAN, Senate Finance Committee, Nov 14, 2007 (verified: C-SPAN2 'Federal Estate Tax / Senate Finance Committee' lower third). Located with auto-captions, then Whisper on 700–770 s: 'Dynastic wealth, the enemy of a meritocracy, is on the rise.' 747.62–751.62. Only 700–770 downloaded.",
 "m96G5i9xoXs": "AUDIO ONLY 🔊 (×2). Firstpost package. Buffett (CNBC, March 2026): 'Until it gets cleared up, I just don't think it makes sense to do a lot of talking.' 45.37–49.87. Gates (town hall): 'I apologize … the mistake that I made. I did nothing illicit. I saw nothing illicit.' 149.61–157.45, stopped before 'victims' at 158.0 (C2). Picture never used: Firstpost's own quote cards, Epstein photos at 80–90 s (C2). Both bites play over our own quote cards; audio needs your confirmation that it is the original CNBC / town-hall sound.",
 "RepELjUv6MY": "DROPPED 🔊: speaker is a news anchor, not Buffett; says '$130 billion' (C5).",
 "HufQqzCidmI": "DROPPED: music only, no speech; video download 403.",
 "y08LYTSN2CM": "DROPPED: no speech; CNBC burned-in captions on every frame (C6), incl. text not in the narration.",
 "dB6PzaB9HLY": "DROPPED: Buzz60 host speaking, not Buffett.",
 "zPPh6WeW034": "DROPPED: his words differ from the narration; vertical Short.",
 "Zidlfeyq3qg": "DROPPED (C2): anchor read, mentions other Epstein associates.",
 "nHL7Komquyo": "NOT USED: vertical CNBC clip with captions. Kindness bite 7.52–26.26 available if you want it in the Close (prompt says muted, so left out).",
 "NGL3uQAQ3gE": "NOT USED: Melinda interview (Bloomberg) — no slot needs it.",
 "r5aYQo7Ubl0": "USED muted: Fortune interview, Buffett close-ups 16–42. Bridge talk, but no 'no two hands' line (so not a 🔊).",
 "EZWZmOKAjHI": "USED muted 62–70 (Gates and Buffett on stage). No-go: Forbes headline/caption cards 0–12, 32–44, 72–92 (wrong figures $4.4B / $147B, C5/C6).",
 "N0ni48RFHpg": "DROPPED: vertical, captions; says $39B / $127B (C5).",
 "kZvizxvPwSc": "USED muted 2–8: Gates and Buffett at a bridge table.",
 "-EkuHx8kCEQ": "NOT USED: blurry crowd footage.",
 "0wS4rEr92oc": "NOT USED: BBC 'dies aged 96' banner on every frame (C3).",
 "BXYjgKylAKE": "USED muted: 60 Minutes (CBS) Buffett close-ups 52–83, cropped to remove the CBS 'The Giving Pledge' banner and 60 Minutes logo (720p source, ~2x upscale).",
 "MjBpI_u3N0s": "NOT USED: same 2007 hearing at 320x240 with CNBC tickers; 7NCpOfswLmk is cleaner.",
 "iRfB9Tuwnjc": "DROPPED: Forbes captions with other figures ($5.47B, $168.4B) on every frame (C5/C6).",
 "vhYXB3bz3vo": "NOT USED: 2008 OWH bridge piece; fans talking, not Buffett/Gates.",
 "mwva_Z0IYbw": "USED muted 80–93: Gates and Buffett side by side (Fox Business), cropped above the 'The Richest Minds' banner and foxbusiness.com bar. No 🔊 line matches the narration. Avoid 186–290 (topic lower thirds, C6).",
 "ZYO6wAYGyQo": "USED muted: CBS Sunday Morning bridge piece, 400x328 → padded on a blurred fill. Buffett at the table 104–118, Gates/Buffett split 130–134. Credits 362+ (has old net-worth figures) avoided.",
 "3R9qqTfpND8": "USED muted: Howard, Susie and Peter at the 2016 meeting (Fox Business).",
 "wj4Xzlk4ywE": "USED muted: Howard, Susie and Peter at one table (Fox Business).",
 "Yc-sZnsW_1U": "NOT USED: Bloomberg '$150 Billion' headline (C5 trap) at 0–22 and 284–316.",
 "PzFEs_9eNsU": "DROPPED: Business Insider captions incl. '$652,619' and '$250,000' (C5/C6).",
 "p923Yk6KFms": "USED muted: drone over the Omaha house 20–76.",
 "ikQ8n6XBrv8": "USED muted: WSJ package archive — Depression crowds 20–26, textile floor 97–101, the early-1950s photo of Warren and Susan Thompson Buffett 201.6–205, annual meeting arena 262–266.",
 "JQVIRz_nD9c": "NOT USED: YAPSS re-upload with burned captions; the 'mistake' line is not in the narration.",
 "9-iTKZFoapk": "DROPPED: Mint package, quote cards and captions on every frame.",
 "_WHySMcUzK8": "DROPPED: one static meme image for 8 minutes.",
 "pgG8RIt7nXo": "DROPPED: AI-generated imagery ('MR BUSINESS' channel) — C1.",
 "AKx5yxyMB3E": "NOT USED: auto-captions rate-limited (429); not needed once the archive above covered the beats.",
 "IouSy8FQm8Y": "NOT USED: auto-captions rate-limited (429); not needed.",
 "KRGnBNlqc-M": "NOT USED: auto-captions rate-limited (429); not needed.",
 "EUj0nCxVmpQ": "NOT USED: captions fetched; nothing the narration needs.",
}
use = {}
for s in slots:
    if s["asset"].startswith("yt:"):
        v, i = s["asset"][3:].split("@"); use.setdefault(v, []).append((float(i), float(i) + s["dur"], s["anchor"], bool(s.get("bite"))))
L = ["# Clip timings (R5)", "", "Every clips.md time was a guess. Each clip was transcribed in full (faster-whisper small.en, word timestamps) and frame-scrubbed (1 frame / 2–3 s strips).",
     "Long sources were located with YouTube auto-captions first, then only the needed minutes were downloaded and transcribed. Clips are cut locally only.", "",
     "## 🔊 bites (VO pauses, -16 LUFS)", "", "| key | source | in–out (s) | words (Whisper) | picture |", "|---|---|---|---|---|"]
for b in TL["inserts"]:
    L.append(f"| {b['key']} | {b['vid']} | {b['a']:.2f}–{b['b']:.2f} | \"{b['line']}\" | {'our quote card (audio only)' if b.get('pic') == 'quote' else 'original footage'} |")
L += ["", "## Every clip", "", "| id | channel · title | clips.md guess | decision / notes | ranges used (source s → slot) |", "|---|---|---|---|---|"]
for v, m in meta.items():
    r = "; ".join(f"{a:.1f}–{b:.1f} → {an}{' 🔊' if bt else ''}" for a, b, an, bt in sorted(use.get(v, [])))
    L.append(f"| [{v}](https://www.youtube.com/watch?v={v}) | {m.get('channel','')} · {m['title'][:60]} | {guess.get(v, '–')} | {N.get(v, 'see strips')} | {r or '–'} |")
open(f"{O}/clip_timings.md", "w", encoding="utf-8").write("\n".join(L)); print(len(L), "lines")
