"""out/warren-buffett/credits.txt: the exact music credit block from scripts/music.md, SFX + stock + photo credits, and a copyright-risk list."""
import json, re, sys
sys.path.insert(0, "videos/warren-buffett"); from picks import ALL
O = "out/warren-buffett"
md = open("scripts/music.md", encoding="utf-8").read()
block = re.search(r"## Description credit block.*?```\n(.*?)```", md, re.S).group(1).strip()
media = json.load(open(f"{O}/media.json")); ic = json.load(open(f"{O}/img_cands.json", encoding="utf-8")); sfx = json.load(open(f"{O}/sfx.json"))
slots = json.load(open(f"{O}/slot_map.json", encoding="utf-8"))["slots"]; cm = json.load(open(f"{O}/clipmeta.json", encoding="utf-8"))
props = json.load(open("renders/warren-buffett.json", encoding="utf-8"))
used_sfx = sorted({x["name"] for x in props["sfx"]})
imgs = list(dict.fromkeys([s["asset"][4:] for s in slots if s["asset"].startswith("img:")] + ALL))
def cand(k): b, i = k.rsplit("_", 1); return ic[b][int(i)]
L = [block, "", "🔊 SOUND EFFECTS (freesound.org)"]
# CC BY 4.0 effects need this exact attribution line in the description (user OK'd the coin drop, 2026-12-06)
for k in used_sfx:
    v = sfx[k]; lic = "CC0" if "zero" in v["license"] else ("CC BY 4.0" if "by/4.0" in v["license"] else v["license"])
    L.append(f'"{v["title"]}" by {v["author"]} ({lic}{", https://creativecommons.org/licenses/by/4.0/ – attribution required" if lic == "CC BY 4.0" else ""}) {v["source_page"]}')
px = {(m["creator"], m["src"]) for m in media.values() if m.get("pexels_id")}
L += ["", "🎞 STOCK FOOTAGE (Pexels)"] + [f"{c} – {u}" for c, u in sorted(px)]
wm = [(k, cand(k)) for k in imgs if "wikimedia" in (cand(k).get("full", "") + cand(k).get("url", ""))]
L += ["", "📷 PHOTOS (Wikimedia Commons; check each file page for the exact author/licence line)"] + [f"{c.get('title','')} – {c.get('url','')}" for k, c in wm]
L += ["", "=" * 70, "COPYRIGHT-RISK LIST (not for the description)", "=" * 70,
      "Third-party footage used under commentary/tribute (fair use / fair dealing). Content ID or manual claims are possible on:"]
yt = {}
for m in media.values():
    if m.get("pexels_id"): continue
    vid = m["src"].split("=")[-1]; yt.setdefault(vid, []).append(m["anchor"])
for vid, an in yt.items():
    c = cm.get(vid, {}); L.append(f"- {c.get('channel','?')}: \"{c.get('title','')}\" ({vid}) in {len(an)} slot(s): {', '.join(an[:6])}{' …' if len(an) > 6 else ''}")
L += ["- Firstpost: Buffett/CNBC and Gates town-hall package (m96G5i9xoXs): AUDIO ONLY, 2 🔊 bites (cleared_up 45.20-50.00 s, gates_denial 149.45-157.65 s) over our own quote cards",
      "HIGHEST RISK: the four 🔊 bites (YAPSS re-upload of the 2010 Berkshire meeting, the 2007 Senate hearing (C-SPAN feed), Firstpost rebroadcast of CNBC and the Gates town hall),",
      "then Fox Business (4 clips), CBS Mornings / 60 Minutes, the WSJ archive package (incl. the 1950s Warren + Susan photo), CNN Business (Fortune-branded bridge interview), Forbes.",
      "",
      "UPLOAD PRIVATE FIRST: let Content ID run on the private upload, check Studio > Copyright for claims, fix or dispute, then publish.",
      "Kevin MacLeod tracks: keep the music credit block in the description; dispute any claim on them with the CC BY 4.0 licence.",
      "The CC BY 4.0 coin drop (mokasza) needs its line in the description too.",
      "", "Press/editorial photos (agency copyright, e.g. Getty/PA/Rex) – most likely to draw a manual claim:"]
for k in imgs:
    c = cand(k)
    if "wikimedia" in (c.get("full", "") + c.get("url", "")): continue
    L.append(f"- {k}: {c.get('url','')}")
open(f"{O}/credits.txt", "w", encoding="utf-8").write("\n".join(L) + "\n")
print("credits.txt", len(L), "lines; sfx", used_sfx, "pexels", len(px), "wikimedia", len(wm), "yt sources", len(yt))
