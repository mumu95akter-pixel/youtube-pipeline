"""Parse a video script into scenes with keywords and media directives.

Script format (tags go on their own line; everything else is narration):

    [TITLE: My Video]
    [CHANNEL: My Channel]                   optional, shown as the on-screen channel bug
    [GRADE: noir]                           optional colour grade: documentary (default), noir,
                                            cinematic

    [SCENE: Opening]
    [KEYWORDS: elon musk, tesla factory]    optional, auto-extracted if missing
    [IMAGE: Elon Musk press conference]     optional, repeatable image search query
    [CLIP: https://youtu.be/abc 1:20-1:25]  optional, repeatable YouTube clip
    [TRANSITION: fade]                      optional: cut fade slide zoom wipe glitch
    [DURATION: 6s]                          optional, otherwise timed from audio
    [LOWER: Elon Musk | CEO, SpaceX]        optional, repeatable lower third (name | role)
    [TEXT: "We will land on Mars by 2030"]  optional, repeatable on-screen text call-out
    [CHAPTER: The Jump]                     optional, starts a chapter (shown as a lower third)
    [MOOD: tense]                           optional: calm tense dramatic mystery
    [FX: shake, alert@bomb]                 optional: shake alert archive slowmo
                                            (effect@word starts it when that word is spoken)
    [TITLECARD]                             optional, show the title card at this scene
    [STOCK: airplane interior]              optional, repeatable Pexels stock video query
    [SFX: radio static]                     optional, repeatable Freesound effect query
    [ONSCREEN: Map of the strait]           optional note of the intended visual (from onscreen.py)
    Narration text for this scene...

Usage:
    python parse_script.py script.txt [-o scenes.json]
"""
import argparse
import json
import re
import sys
from collections import Counter

TAG_RE = re.compile(r"^\[\s*(\w+)\s*(?::\s*(.*?))?\s*\]$")
CLIP_RE = re.compile(r"^(\S+)\s+([\d:.]+)\s*-\s*([\d:.]+)$")
DURATION_RE = re.compile(r"^(\d+(?:\.\d+)?)\s*(ms|s)?$")
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'’-]*")
# Runs of Capitalized words, e.g. "Elon Musk", "White House", "NASA"
PROPER_RE = re.compile(r"[A-Z][\w'’.-]*(?:\s+[A-Z][\w'’.-]*)*")

TRANSITIONS = {"cut", "fade", "slide", "zoom", "wipe", "glitch"}
DEFAULT_TRANSITION = "cut"
MOODS = {"calm", "tense", "dramatic", "mystery"}
GRADES = {"documentary", "noir", "cinematic"}
FLAG_TAGS = {"TITLECARD"}  # tags that take no value
EFFECTS = {"shake", "alert", "archive", "slowmo"}
MAX_KEYWORDS = 8

STOPWORDS = frozenset("""
a about above after again against all also am an and any are as at be because been
before being below between both but by can could did do does doing down during each
even ever every few for from further get got had has have having he her here hers
herself him himself his how however i if in into is it its itself just like made make
many may me might more most much must my myself never new no nor not now of off often
on once one only or other our ours ourselves out over own really said same say says
she should since so some still such than that the their theirs them themselves then
there these they thing things this those though through to too under until up upon us
very was we well were what when where which while who whom why will with would yet you
your yours yourself yourselves today year years time way back first last next people
""".split())


class ScriptError(Exception):
    pass


def parse_timestamp(text):
    """'85', '1:25', '0:01:25.5' -> milliseconds."""
    parts = text.split(":")
    if len(parts) > 3:
        raise ValueError(text)
    seconds = 0.0
    for part in parts:
        seconds = seconds * 60 + float(part)
    return int(round(seconds * 1000))


def parse_duration(text):
    """'6s', '6', '1500ms', '0:06' -> milliseconds."""
    m = DURATION_RE.match(text)
    if m:
        value, unit = float(m.group(1)), m.group(2) or "s"
        return int(round(value if unit == "ms" else value * 1000))
    return parse_timestamp(text)


def extract_entities(text):
    """Proper-noun phrases (people, places, orgs) - best for image search."""
    found = []
    for m in PROPER_RE.finditer(text):
        words = [w.rstrip(".") for w in m.group().split()]
        words[-1] = re.sub(r"['’]s$", "", words[-1])
        while words and words[0].lower() in STOPWORDS:
            words.pop(0)
        if not words:
            continue
        before = text[: m.start()].rstrip()
        at_sentence_start = not before or before[-1] in ".!?\"“"
        # A lone capitalized word starting a sentence is usually not a name,
        # unless it is an acronym like NASA
        is_acronym = len(words[0]) > 1 and words[0].isupper()
        if len(words) == 1 and at_sentence_start and m.group() == words[0] and not is_acronym:
            continue
        found.append(" ".join(words))
    return dedupe(found)


def extract_terms(text, exclude, limit=5):
    """Most frequent content words not already covered by entities."""
    excluded = {w.lower() for phrase in exclude for w in phrase.split()}
    words = [w.lower().strip("'’-") for w in WORD_RE.findall(text)]
    words = [re.sub(r"['’]s$", "", w) for w in words]
    counts = Counter(
        w for w in words if len(w) > 2 and w not in STOPWORDS and w not in excluded
    )
    # Counter preserves first-seen order for ties
    return [w for w, _ in counts.most_common(limit)]


def dedupe(items):
    seen, out = set(), []
    for item in items:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


def new_scene(index, title, line_no):
    return {
        "index": index,
        "title": title or f"Scene {index}",
        "line": line_no,
        "narration": [],
        "keywords": [],
        "images": [],
        "clips": [],
        "transition": DEFAULT_TRANSITION,
        "duration_ms": None,
        "lower_thirds": [],
        "callouts": [],
        "chapter": None,
        "mood": "calm",
        "fx": [],
        "fx_at": {},
        "title_card": False,
        "stock_queries": [],
        "sfx_queries": [],
        "onscreen": None,
    }


def apply_tag(scene, name, value, line_no, errors, warnings):
    where = f"line {line_no}"
    if name == "TITLECARD":
        scene["title_card"] = True
        return
    if not value:
        errors.append(f"{where}: [{name}] needs a value")
        return
    if name == "KEYWORDS":
        scene["keywords"] += [k.strip() for k in value.split(",") if k.strip()]
    elif name == "IMAGE":
        scene["images"].append(value)
    elif name == "CLIP":
        m = CLIP_RE.match(value)
        if not m:
            errors.append(f"{where}: [CLIP] must be 'URL start-end', got '{value}'")
            return
        url, start, end = m.groups()
        try:
            start_ms, end_ms = parse_timestamp(start), parse_timestamp(end)
        except ValueError:
            errors.append(f"{where}: bad timestamp in [CLIP: {value}]")
            return
        if end_ms <= start_ms:
            errors.append(f"{where}: clip end must be after start")
            return
        scene["clips"].append({"url": url, "start_ms": start_ms, "end_ms": end_ms})
    elif name == "TRANSITION":
        t = value.lower()
        if t not in TRANSITIONS:
            warnings.append(f"{where}: unknown transition '{value}', using '{DEFAULT_TRANSITION}'")
            t = DEFAULT_TRANSITION
        scene["transition"] = t
    elif name == "LOWER":
        title, _, role = value.partition("|")
        scene["lower_thirds"].append({"name": title.strip(), "role": role.strip()})
    elif name == "TEXT":
        scene["callouts"].append(value.strip().strip('"“”'))
    elif name == "CHAPTER":
        scene["chapter"] = value
    elif name == "MOOD":
        if value.lower() not in MOODS:
            warnings.append(f"{where}: unknown mood '{value}', using 'calm'")
        else:
            scene["mood"] = value.lower()
    elif name == "FX":
        for item in (f.strip().lower() for f in value.split(",")):
            fx, _, word = item.partition("@")
            if fx in EFFECTS:
                scene["fx"].append(fx)
                if word:
                    scene["fx_at"][fx] = word.strip()
            else:
                warnings.append(f"{where}: unknown effect '{fx}' ignored")
    elif name == "STOCK":
        scene["stock_queries"].append(value)
    elif name == "SFX":
        scene["sfx_queries"].append(value)
    elif name == "ONSCREEN":
        scene["onscreen"] = value
    elif name == "DURATION":
        try:
            scene["duration_ms"] = parse_duration(value)
        except ValueError:
            errors.append(f"{where}: bad duration '{value}'")
    else:
        warnings.append(f"{where}: unknown tag [{name}] ignored")


def finish_scene(scene, warnings):
    narration = " ".join(scene.pop("narration"))
    scene["narration"] = narration
    if not narration:
        warnings.append(f"line {scene['line']}: scene '{scene['title']}' has no narration")

    entities = extract_entities(narration)
    terms = extract_terms(narration, entities)
    scene["entities"] = entities
    scene["keywords"] = dedupe(scene["keywords"] + entities + terms)[:MAX_KEYWORDS]

    # Image search queries: explicit [IMAGE] tags win, then named entities,
    # then a fallback built from the top keywords.
    queries = scene.pop("images")
    has_other_media = scene["stock_queries"] or scene["clips"]
    if not queries and not has_other_media:
        queries = entities[:3]
    if not queries and not has_other_media and scene["keywords"]:
        queries = [" ".join(scene["keywords"][:2])]
    scene["image_queries"] = queries
    return scene


def parse_script(text):
    title, channel, grade, scenes, errors, warnings = None, None, "documentary", [], [], []
    scene = None

    for line_no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        m = TAG_RE.match(line)
        if not m:
            if scene is None:  # narration before any [SCENE] -> implicit first scene
                scene = new_scene(1, None, line_no)
            scene["narration"].append(line)
            continue

        name, value = m.group(1).upper(), (m.group(2) or "").strip()
        if name == "TITLE":
            title = value
        elif name == "CHANNEL":
            channel = value
        elif name == "GRADE":
            if value.lower() in GRADES:
                grade = value.lower()
            else:
                warnings.append(f"line {line_no}: unknown grade '{value}', using '{grade}'")
        elif name == "SCENE":
            if scene is not None:
                scenes.append(finish_scene(scene, warnings))
            scene = new_scene(len(scenes) + 1, value, line_no)
        elif scene is None:
            errors.append(f"line {line_no}: [{name}] must come after a [SCENE] tag")
        else:
            apply_tag(scene, name, value, line_no, errors, warnings)

    if scene is not None:
        scenes.append(finish_scene(scene, warnings))
    if not scenes:
        errors.append("script has no scenes")
    if errors:
        raise ScriptError("\n".join(errors))
    return {"title": title, "channel": channel, "grade": grade, "scenes": scenes}, warnings


def main():
    parser = argparse.ArgumentParser(description="Parse a video script into scenes.")
    parser.add_argument("script", help="Path to script text file")
    parser.add_argument("-o", "--output", help="Optional path to write JSON output")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252

    try:
        with open(args.script, encoding="utf-8") as f:
            result, warnings = parse_script(f.read())
    except (OSError, ScriptError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    for w in warnings:
        print(f"Warning: {w}", file=sys.stderr)

    output = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
    print(output)


if __name__ == "__main__":
    main()
