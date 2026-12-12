"""out/supermodels-90s/credits.txt: description credit block (music, Pexels stock, CC photo attributions) + a copyright-risk list.
Only assets actually used in renders/supermodels-90s.json are listed."""
import json, collections
O = "out/supermodels-90s"
blob = open("renders/supermodels-90s.json", encoding="utf-8").read()
IMG = json.load(open(f"{O}/image_ledger.json", encoding="utf-8"))
PX = json.load(open(f"{O}/px_used.json", encoding="utf-8"))
CC = json.load(open(f"{O}/clips_cut.json", encoding="utf-8"))
used = lambda f: f in blob  # noqa: E731

L = ["DESCRIPTION CREDIT BLOCK (paste into the YouTube description)", "=" * 70, "",
     "🎵 MUSIC"] + [f'"{t}" Kevin MacLeod (incompetech.com)' for t in ("Funkorama", "Bossa Antigua", "Cool Vibes", "Gymnopedie No 1", "Wallpaper", "Local Forecast - Elevator", "Clean Soul")] + [
     "Licensed under Creative Commons: By Attribution 4.0 License", "http://creativecommons.org/licenses/by/4.0/", ""]
px = sorted({(v["creator"], v["src"]) for v in PX.values() if used(v["file"])})
L += ["🎞 STOCK FOOTAGE (Pexels)"] + [f"{c} – {u}" for c, u in px]
imgs = {k: v for k, v in IMG.items() if used(k.replace("public/", ""))}
cc = [(k, v) for k, v in sorted(imgs.items()) if v.get("lic")]
if cc:
    L += ["", "📷 PHOTOS (Creative Commons; attribution as required by each licence)"]
    for k, v in cc:
        L.append(f"{v.get('title') or k.rsplit('/', 1)[-1]} – {v.get('artist') or 'unknown author'} – {v['lic']} – {v.get('src') or v.get('file_url')}")
L += ["", "News, interview and trailer excerpts are used for commentary and identification under fair use / fair dealing.", "",
      "=" * 70, "COPYRIGHT-RISK LIST (not for the description)", "=" * 70, "",
      "UPLOAD AS **UNLISTED** FIRST: let Content ID finish, check Studio > Copyright for claims, fix or dispute, then decide on public.",
      "Music: 7 Kevin MacLeod tracks (CC BY 4.0). The credit block above MUST be in the description. Content ID sometimes flags MacLeod tracks; dispute with the CC BY licence if so.",
      "Timing: publish BEFORE December 18 (scene 34: Avengers: Doomsday is 'the biggest movie of the month').",
      "", "Third-party clips (channel: title, video id, scenes):"]
by = collections.defaultdict(lambda: {"scenes": set(), "n": 0})
for v in CC.values():
    if not used(v["file"]): continue
    k = (v.get("channel") or "?", v.get("title") or "", v.get("yt") or v["url"].split("=")[-1])
    by[k]["scenes"].add(v["scene"]); by[k]["n"] += 1
for (ch, t, vid), d in sorted(by.items(), key=lambda x: (-x[1]["n"], x[0][0])):
    L.append(f"- {ch}: \"{t}\" ({vid}) – {d['n']} clip(s), scene(s) {', '.join(sorted(d['scenes']))}")
L += ["", "Highest claim risk: film/TV trailers (Avengers: Doomsday / Marvel, Star Trek: Strange New Worlds / Paramount+, The Fifth Element / StudioCanal,",
      "Le Crime du 3e étage / Allociné), Top Gear (BBC), Mask Singer (Antena 3), then news archives (AP, ABC News/GMA, INA) and the non-official CoutureDaily McQueen upload.", "",
      "Photos without a Creative Commons licence (press / agency / social media; most likely to draw a manual claim):"]
for k, v in sorted(imgs.items()):
    if not v.get("lic"):
        L.append(f"- {k.rsplit('/', 1)[-1]}: {v.get('src') or v.get('file_url') or v.get('origin')}")
open(f"{O}/credits.txt", "w", encoding="utf-8").write("\n".join(L) + "\n")
print("credits.txt", len(L), "lines; pexels", len(px), "cc photos", len(cc), "other photos", len(imgs) - len(cc), "yt sources", len(by))
