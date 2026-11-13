"""credits.txt for the Jennifer Lawrence video -> out/jennifer-lawrence/credits.txt (built from what was actually used)."""
import json, os
O = "out/jennifer-lawrence"
slots = json.load(open(f"{O}/slot_map.json"))["slots"]; media = json.load(open(f"{O}/media.json"))
META = {m["id"]: m for m in json.load(open(f"{O}/clipmeta.json")) if "id" in m}; USED = json.load(open(f"{O}/img_used.json")); SFX = json.load(open(f"{O}/sfx.json"))
def tc(t): return f"{int(t // 60)}:{t % 60:05.2f}"
L = ["WHAT HAPPENED TO JENNIFER LAWRENCE'S FACE? AND 19 MORE STARS — SENPAI (Amuse)", "Credits and sources", "",
     "MUSIC", "Investigations, Deliberate Thought, Clean Soul, Hidden Agenda, Darkest Child, Gymnopedie No 1 — Kevin MacLeod (incompetech.com)",
     "  Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/",
     "  >>> Replace this line with each track's exact text from YouTube Studio > Audio Library > 'Copy credit'.",
     "On The Flip — The Grey Room / Density & Time (YouTube Audio Library; copy the Studio credit if one is shown)",
     "The Great Pig In The Sty — Ezra Lipp (YouTube Audio Library; copy the Studio credit if one is shown)",
     "Ether — Silent Partner · Wistful Harp — Andrew Huang · Blue Skies — Silent Partner (YouTube Audio Library, no attribution required)", "",
     "VIDEO CLIPS (each 3-8 s on screen, used for commentary and criticism; times = source in/out)"]
byvid = {}
for s in slots:
    if s["type"] != "CLIP": continue
    vid, ins = s["asset"][3:].split("@"); byvid.setdefault(vid, []).append(f"{float(ins):.1f}-{float(ins) + s['dur']:.1f}s" + (" (own voice)" if s.get("bite") else ""))
for vid, ws in byvid.items():
    m = META.get(vid, {}); L.append(f"- {m.get('channel')} — \"{m.get('title')}\" ({m.get('date')}) https://www.youtube.com/watch?v={vid} — used {', '.join(ws)}")
L += ["", "STOCK VIDEO (Pexels License)"]
for k, v in sorted(media.items()):
    if v.get("pexels_id"): L.append(f"- {v['src']} by {v['creator']} ({v.get('creator_url', '')}) — slot {k}")
L += ["", "IMAGES (source page; licence where known)"]
for k, v in sorted(USED.items()):
    lic = f" — {v['lic']}, {v.get('artist')}" if v.get("lic") else " — press/editorial photo, used for commentary"
    L.append(f"- {k}: {v.get('src')}{lic}")
L += ["", "SOUND EFFECTS (Freesound)"]
for k, v in SFX.items(): L.append(f"- {k}: \"{v.get('title')}\" — {v.get('license')} — {v.get('url', '')}")
L += ["", "SOURCES QUOTED ON SCREEN", "The Cut (New York magazine), The Megyn Kelly Show, Know Your Meme, Science News (Jenkins et al. 2011), JAMA Facial Plastic Surgery (Rutgers 2018),",
      "Out of the Corner (Jennifer Grey, 2022), People, Vogue, KUWTK (E!), Call Her Daddy, Instagram, Sunday Times, Porter, The Sun, British Vogue, Elle, Variety, HuffPost,",
      "Men's Health, Glamour, Interview magazine, The New Yorker, Page Six, ASPS 2024 statistics.", "",
      "COPYRIGHT RISK NOTES (for the upload)",
      "HIGHEST risk: film/TV footage and stills — Dirty Dancing (1987) stills and footage (via ABC Nightline), The Hills (MTV), KUWTK (E!), the Oscars broadcast (2013, 2025),",
      "  When Harry Met Sally / Sleepless in Seattle / You've Got Mail posters, Silver Linings Playbook poster.",
      "News networks: E! News, Entertainment Tonight, Access Hollywood, ABC News / Nightline / GMA, CBS New York, CBS Mornings, Inside Edition, People, Page Six, LA Times, BANG Showbiz.",
      "Podcast / creator bites: The Megyn Kelly Show, Call Her Daddy, Doctor Youn (Short), Chassuhdee (Short), PinkNews.",
      "Small/other channels: ONTIME (Elle 2014 arrivals).",
      "Magazine covers: People (Jan 2010), Vogue (2022), British Vogue (Sept 2022), Interview magazine (2023), Linda Evangelista 1990s covers.",
      "Press photos of real people (red carpets, premieres); Wikimedia Commons photos carry their own CC licences above.",
      "Every clip is 8 s or less and is used for commentary and criticism, with the source named on screen.",
      "Defamation care: every claim about a procedure is attributed to the person's own words or labelled CLAIM / OPINION / REACTION; surgeon views carry",
      "  'Has not examined her'; stamps are neutral (CONFIRMED / REVERSED / DENIED / NO COMMENT / NOT PROVEN).",
      "", "REMINDER: upload as UNLISTED first and wait for YouTube's copyright check before publishing."]
open(f"{O}/credits.txt", "w", encoding="utf-8").write("\n".join(L)); print(len(L), "lines")
