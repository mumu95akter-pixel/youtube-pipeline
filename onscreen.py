"""Convert an "ON SCREEN" style script into the tagged format parse_script.py reads.

Input format:

    Video title on the first line
    HOOK (0:00-0:15)                         section header -> [CHAPTER]
    [ON SCREEN: Map of the strait. "SEPT 14"] visual direction for the next paragraph
    Narration paragraph...                    every paragraph becomes its own scene
    FOOTAGE NEEDS:                            optional; its search terms are matched to scenes
    - Search for REAL images: a, b, c
    - Search Pexels for stock VIDEO: d, e

Quoted text in an ON SCREEN direction becomes an on-screen call-out, proper
nouns in it become image searches, and moods/effects/sounds are guessed from
the words. The output is a normal tagged script: review and edit it, then run
parse_script.py on it.

Usage:
    python onscreen.py scripts/story.txt -o scripts/story.tagged.txt
                       [--grade cinematic] [--channel "Name"]
"""
import argparse
import re
import sys

from parse_script import extract_entities

HEADER_RE = re.compile(
    r"^(?P<label>[A-Z][A-Z ]*?(?: \d+)?)(?::\s*(?P<name>.+?))?\s*"
    r"\(\s*\d+:\d+\s*[–-]\s*\d+:\d+\s*\)\s*$")
ONSCREEN_RE = re.compile(r"^\[\s*ON SCREEN\s*:\s*(.*?)\s*\]$", re.I)
QUOTE_RE = re.compile(r"[\"“]([^\"”]+)[\"”]")
CAPTION_RE = re.compile(r"\b(?:Caption|Label)\s*:\s*[\"“]?([^\"”]+?)[\"”]?\s*\.?$", re.I)
NEEDS_RE = re.compile(r"^-\s*Search (?:for )?(?P<kind>.+?):\s*(?P<terms>.+)$", re.I)

# (pattern on the scene's words, mood, effects, sound effect query)
CUES = [
    (r"missile|struck|strike|projectile|hit the ship|hurt|explosion", "dramatic", ["shake"], "distant explosion rumble"),
    (r"world war|wwii|armed guard|1980s|tanker war", "tense", ["archive"], "old film projector"),
    (r"speculation|can't confirm|cannot|careful|no way to tell|isn't proof|declined", "mystery", [], None),
    (r"headline|reported|news|warning", "tense", [], "news teletype"),
    (r"ocean|sea|ship|strait|gulf", "tense", [], "ocean waves ship deck"),
]


def parse_source(text):
    title, chapter, onscreen, scenes, needs = None, None, None, [], {"image": [], "video": []}
    in_needs = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if in_needs:
            m = NEEDS_RE.match(line)
            if m:
                kind = "video" if "video" in m["kind"].lower() else "image"
                needs[kind] += [t.strip() for t in m["terms"].split(",") if t.strip()]
            continue
        if line.upper().startswith("FOOTAGE NEEDS"):
            in_needs = True
            continue
        if title is None:
            title = line
            continue
        if m := HEADER_RE.match(line):
            chapter = (m["name"] or m["label"].title()).strip()
            chapter = chapter[0].upper() + chapter[1:]
            continue
        if m := ONSCREEN_RE.match(line):
            onscreen = m[1]
            continue
        scenes.append({"chapter": chapter, "onscreen": onscreen, "narration": line})
        chapter = onscreen = None
    return title, scenes, needs


def matches(term, text):
    words = [w for w in re.findall(r"[a-z0-9]+", term.lower()) if len(w) > 2]
    return words and all(w in text for w in words)


def short_title(text, words=5):
    out = re.findall(r"[\w'’.,-]+", text)[:words]
    return " ".join(out).rstrip(".,:;")


def callouts(onscreen):
    caption = CAPTION_RE.search(onscreen)
    quotes = [q.strip() for q in QUOTE_RE.findall(onscreen)]
    if caption:
        return [caption[1].strip()]
    if not quotes:
        return []
    # A row of short labels ("WHAT'S CONFIRMED", ...) reads best as one card
    if len(quotes) > 1 and all(len(q) <= 25 for q in quotes):
        return [" · ".join(quotes)]
    return [quotes[0]]


def to_tagged(title, scenes, needs, grade, channel):
    out = [f"[TITLE: {title}]"]
    if channel:
        out.append(f"[CHANNEL: {channel}]")
    out += [f"[GRADE: {grade}]", ""]

    for n, s in enumerate(scenes, 1):
        visual = s["onscreen"] or ""
        words = f"{visual} {s['narration']}".lower()
        mood, fx, sfx = "tense", [], []
        for pattern, cue_mood, cue_fx, cue_sfx in CUES:
            if re.search(pattern, words):
                mood = mood if mood == "dramatic" else cue_mood
                fx += [f for f in cue_fx if f not in fx]
                if cue_sfx and not sfx:
                    sfx.append(cue_sfx)

        images = [e for e in extract_entities(QUOTE_RE.sub("", visual)) if len(e) > 3][:2]
        images += [t for t in needs["image"] if matches(t, words) and t not in images][:2]
        stock = [t for t in needs["video"] if matches(t, words)][:1]

        out.append(f"[SCENE: {short_title(s['narration'])}]")
        if s["chapter"]:
            out.append(f"[CHAPTER: {s['chapter']}]")
        transition = "zoom" if s["chapter"] else "glitch" if callouts(visual) else "cut"
        out.append(f"[TRANSITION: {'fade' if n == 1 else transition}]")
        out.append(f"[MOOD: {mood}]")
        if fx:
            out.append(f"[FX: {', '.join(fx)}]")
        if visual:
            out.append(f"[ONSCREEN: {visual}]")
        out += [f"[IMAGE: {q}]" for q in images]
        out += [f"[STOCK: {q}]" for q in stock]
        out += [f"[SFX: {q}]" for q in sfx]
        out += [f"[TEXT: {c}]" for c in callouts(visual)]
        out += [s["narration"], ""]
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description="Convert an ON SCREEN script to tagged format.")
    parser.add_argument("script", help="Script with ON SCREEN directions")
    parser.add_argument("-o", "--output", required=True, help="Tagged script to write")
    parser.add_argument("--grade", default="cinematic", help="Colour grade (default cinematic)")
    parser.add_argument("--channel", help="Channel name for the on-screen bug")
    args = parser.parse_args()

    with open(args.script, encoding="utf-8") as f:
        title, scenes, needs = parse_source(f.read())
    if not scenes:
        print("Error: no narration found", file=sys.stderr)
        sys.exit(1)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(to_tagged(title, scenes, needs, args.grade, args.channel))
    chapters = sum(1 for s in scenes if s["chapter"])
    print(f"{len(scenes)} scenes in {chapters} chapters; wrote {args.output}")


if __name__ == "__main__":
    main()
