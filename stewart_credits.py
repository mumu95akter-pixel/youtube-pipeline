"""credits.txt for the Stewart tribute -> out/stewart/credits.txt (and credits.txt in the repo root).

Everything comes from the build caches: out/stewart/clips.json (clips), scenes.json (images), sfx.json (Freesound).
"""
import json, os

OUT = "out/stewart"
clips = json.load(open(f"{OUT}/clips.json"))
scenes = json.load(open(f"{OUT}/scenes.json", encoding="utf-8"))["scenes"]
sfx = json.load(open(f"{OUT}/sfx.json"))
props = json.load(open("renders/stewart.json"))
used_files = {s.get("file") for s in props["slots"]}


def ts(sec):
    sec = int(sec)
    return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}" if sec >= 3600 else f"{sec // 60}:{sec % 60:02d}"


L = []
L.append("CREDITS: Sir Patrick Stewart Has Died at 86. The Life Behind the Captain")
L.append("Channel: SENPAI (host: Amuse), Celebrity News")
L.append("")
L.append("== MUSIC ==")
L.append("Heartbreaking by Kevin MacLeod (incompetech.com)")
L.append("Licensed under Creative Commons: By Attribution 4.0 License")
L.append("http://creativecommons.org/licenses/by/4.0/")
L.append("Heroic Age by Kevin MacLeod (incompetech.com)")
L.append("Licensed under Creative Commons: By Attribution 4.0 License")
L.append("http://creativecommons.org/licenses/by/4.0/")
L.append("(If YouTube Studio's Audio Library shows a different credit line for either track, paste that line instead.)")
L.append("Wistful Harp by Andrew Huang (YouTube Audio Library)")
L.append("")
L.append("== YOUTUBE CLIPS (cut locally, 0.5s handles; shown as used in the edit) ==")
for c in clips:
    used = any(s.get("ref") == os.path.basename(c["file"])[:-4] for s in props["slots"])
    tag = "FAN UPLOAD" if c["fan"] else "official / news"
    L.append(f"{c['file']}  [{tag}]{'' if used else '  (downloaded, NOT used in the edit)'}")
    L.append(f"   channel: {c.get('channel') or '?'}  |  \"{c.get('title') or '?'}\"")
    L.append(f"   https://www.youtube.com/watch?v={c['id']}  {ts(c['start'])}-{ts(c['end'])}")
    L.append(f"   {c['note']}{'  [timestamps picked from a preview, not checked against a transcript]' if not c['verified'] else ''}")
L.append("")
L.append("== IMAGES (DuckDuckGo image search; check each licence before relying on it) ==")
for s in scenes:
    for im in s.get("image_files", []):
        if os.path.exists("public/" + im["file"]):
            L.append(f"{im['file']}: {im.get('source_page')}")
L.append("")
L.append("== STOCK VIDEO (Pexels licence, free for commercial use) ==")
for s in scenes:
    for c in s.get("clip_files", []):
        if c.get("source") == "pexels" and os.path.exists("public/" + c["file"]):
            L.append(f"{c['file']}: {c.get('source_page') or c.get('url')}  by {c.get('author') or c.get('user') or 'Pexels contributor'}")
L.append("")
L.append("== SOUND EFFECTS (Freesound) ==")
for k, v in sfx.items():
    L.append(f"{k}: \"{v.get('title')}\" by {v.get('author')}  {v.get('license')}  {v.get('source_page')}")
L.append("")
L.append("== COPYRIGHT RISKS ==")
L.append("HIGHEST RISK: fan uploads. These are unofficial re-uploads of studio and event footage, so the uploader has no right to license them and Content ID or a takedown is most likely:")
for c in clips:
    if c["fan"] and any(s.get("ref") == os.path.basename(c["file"])[:-4] for s in props["slots"]):
        L.append(f"   - {c['file']}  {c['note']}  (https://www.youtube.com/watch?v={c['id']})")
L.append("   Comicpalooza panel clips (scene_03_02, scene_12_01), the TNG 'Make it so' and facepalm clips, the Picard S3 'Engage' finale and the Doctor Strange 2 Illuminati scene.")
L.append("HIGH: news-network footage (Sky News, CBS News, NBC, ITV News, BBC News, E! News, AP Archive). Broadcasters claim their footage; short clips with commentary help but do not guarantee fair use.")
L.append("HIGH: studio trailers and promos (20th Century Fox / Disney: X-Men, Logan; Paramount: First Contact trailer and Picard S3 teaser; Amazon MGM: The Sheep Detectives; Marvel: Avengers: Doomsday).")
L.append("MEDIUM: TV clips (TBS American Dad, The Graham Norton Show / BBC, BBC Studios Parkinson, Team Coco, TimesTalks, Broadway.com).")
L.append("MEDIUM: images from news and entertainment sites (press, red carpet, production stills) are usually copyrighted and not licensed for reuse.")
L.append("LOW: Pexels stock video, Freesound CC0 / CC-BY effects, Kevin MacLeod CC BY music (attribution required, see above).")
L.append("Every clip is short, narrated over, captioned and used for commentary on a death. That supports a fair-use argument but is not a licence.")
open(f"{OUT}/credits.txt", "w", encoding="utf-8").write("\n".join(L) + "\n")
print(f"wrote {OUT}/credits.txt ({len(L)} lines)")
