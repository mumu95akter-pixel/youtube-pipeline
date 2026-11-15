"""out/jaden-smith/credits.txt: every clip (channel + URL + timestamps), image source, Pexels video + creator, SFX + licence, music, copyright risks."""
import json, sys
sys.path.insert(0, "jdn"); from picks import GFX_PHOTO
O = "out/jaden-smith"
slots = json.load(open(f"{O}/slot_map.json"))["slots"]; META = {m["id"]: m for m in json.load(open(f"{O}/clipmeta.json")) if "id" in m}
USED = json.load(open(f"{O}/img_used.json")); PX = json.load(open(f"{O}/px_cands.json")); SFX = json.load(open(f"{O}/sfx.json"))
L = ["CREDITS: Jaden Smith & Michèle Lamy \"Engaged\"? The Truth About Will Smith's Son (SENPAI, host Amuse)", "",
     "Every clip is 8 seconds or less and is used for commentary, criticism and news reporting.", "", "== VIDEO CLIPS (YouTube; channel, URL, seconds used) =="]
clips = {}
for s in slots:
    if s["asset"].startswith("yt:"):
        v, i = s["asset"][3:].split("@"); clips.setdefault(v, []).append(f"{float(i):.1f}-{float(i) + s['dur']:.1f}s" + (" (dialogue bite)" if s.get("bite") else ""))
clips.setdefault("s_Ym0g0Dgqc", []).append("18.0-? (08 split panel)")
for v, w in clips.items():
    m = META.get(v, {}); L.append(f"- {m.get('channel')}: \"{m.get('title')}\" https://www.youtube.com/watch?v={v}  [{', '.join(w)}]")
L += ["", "== IMAGES (source pages) =="]
keys = sorted({s["asset"][4:] for s in slots if s["asset"].startswith("img:")} | {k for v in GFX_PHOTO.values() for k in v})
for k in keys:
    u = USED.get(k, {}); lic = f" | {u.get('lic')} | {u.get('artist')}" if u.get("lic") else " | press/editorial photo, commentary use"
    L.append(f"- {k}: {u.get('src')}{lic}")
L += ["", "== PEXELS VIDEOS (Pexels licence) =="]
pxs = {s["asset"] for s in slots if s["asset"].startswith("px:")} | {"px:courthouse#0", "px:stage_spot#0", "px:school_hallway#0"}
for a in sorted(pxs):
    k, i = a[3:].split("#"); c = PX[k]["cands"][int(i)]; L.append(f"- {c['url']} by {c['user']} ({c['user_url']})")
L += ["", "== SOUND EFFECTS (Freesound) =="]
for k, v in SFX.items(): L.append(f"- {k}: \"{v.get('title')}\" by {v.get('author') or v.get('username')} | {v.get('license')}")
L += ["", "== MUSIC (YouTube Audio Library) ==",
      "Kevin MacLeod tracks: paste the exact 'Copy credit' lines from YouTube Studio > Audio Library here and in the description:",
      "- Hidden Agenda, Kevin MacLeod (incompetech.com), CC BY 4.0",
      "- Darkest Child, Kevin MacLeod (incompetech.com), CC BY 4.0",
      "- Clean Soul, Kevin MacLeod (incompetech.com), CC BY 4.0",
      "- Deliberate Thought, Kevin MacLeod (incompetech.com), CC BY 4.0",
      "- Investigations, Kevin MacLeod (incompetech.com), CC BY 4.0",
      "  Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/",
      "- On The Flip, The Grey Room / Density & Time (YouTube Audio Library)",
      "- The Great Pig In The Sty, Ezra Lipp (YouTube Audio Library)",
      "- Wistful Harp, Andrew Huang (YouTube Audio Library)",
      "- Jazz in Paris, Media Right Productions (YouTube Audio Library)",
      "- Blue Skies, Silent Partner (YouTube Audio Library)",
      "", "== COPYRIGHT RISK NOTES ==",
      "HIGHEST risk: film clips from The Pursuit of Happyness, The Karate Kid, After Earth (Sony Pictures / Columbia) and the Oscars 2022 broadcast (via E! News).",
      "Music videos used as PICTURE ONLY (muted, our music bed continues): Never Say Never (Justin Bieber ft. Jaden), Icon (Jaden).",
      "Talk/news networks: The Ellen Show, TODAY, Good Morning America, E! News, CBS News, USA TODAY, AP Archive, ABC 10 News, The Tonight Show Starring Jimmy Fallon, Vanity Fair. (Guardian News clip was not used.)",
      "Fashion-house footage: Christian Louboutin (official channel), SHOWstudio. (Art Basel clip was age-gated and not used.)",
      "Other-creator uploads: WorldStar (fake-photo example, blurred), Blurred Culture (Camp Flog Gnaw), Paris Videostars, People_in_pfw, MaisonChaplin. (Simulizi Na Sauti, ALL URBAN CENTRAL, danijal2, Sorbet: not used.)",
      "Press photos of real people (Jaden Smith, Michèle Lamy, Rick Owens, Will Smith, Jada Pinkett Smith, Jackie Chan, Tyler, the Creator, Christian Louboutin) from news/fashion sites and Wikimedia Commons.",
      "Every clip is 8 seconds or less and used for commentary.",
      "", "== DEFAMATION CARE ==",
      "The rumor is never stated as fact. The viral 'couple' photos (reported as AI-made or edited) appear only in scene 01, blurred and stamped UNVERIFIED / AI?.",
      "Jaden Smith and Michèle Lamy are never shown in the same frame (split screens use separate panels with a divider).",
      "Every claim is attributed: Parade, Fashion Times, ABC 10 News, anonymous posts. X posts are recreated, handles and avatars redacted, tagged RECREATED and CLAIM.",
      "", "UPLOAD: publish as UNLISTED first and wait for YouTube's copyright check before making it public."]
open(f"{O}/credits.txt", "w", encoding="utf-8").write("\n".join(L)); print(len(L), "lines")
