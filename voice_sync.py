"""Time each scene to a voiceover by aligning the script to a transcript.

faster-whisper transcribes the voiceover with word timestamps; the script's
words are matched against the transcript, so each scene starts just before
its paragraph is spoken. Scenes are kept at least MIN_SCENE_MS long.

Usage:
    python voice_sync.py scenes.json public/audio/voiceover.mp3 [-o out.json]
                         [--model base.en]
"""
import argparse
import difflib
import json
import os
import re
import sys

import librosa

MIN_SCENE_MS = 3000
LEAD_MS = 250  # cut this long before the first word of a paragraph

NUMBER_WORDS = {
    "0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five",
    "6": "six", "7": "seven", "8": "eight", "9": "nine", "10": "ten",
}


def tokens(text):
    words = re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower().replace("’", "'"))
    return [NUMBER_WORDS.get(w, w) for w in words]


def transcribe(path, model_name):
    from faster_whisper import WhisperModel, download_model

    # Download into a plain folder: the default Hugging Face cache uses
    # symlinks, which Windows blocks without admin rights / Developer Mode
    model_dir = os.path.join(os.path.expanduser("~"), ".cache", "faster-whisper", model_name)
    if not os.path.exists(os.path.join(model_dir, "model.bin")):
        download_model(model_name, output_dir=model_dir)
    model = WhisperModel(model_dir, device="cpu", compute_type="int8")
    # Decode with librosa (16 kHz mono) instead of letting faster-whisper use
    # PyAV, whose newest release is incompatible with faster-whisper 1.2
    audio, _ = librosa.load(path, sr=16000, mono=True)
    segments, _ = model.transcribe(audio, word_timestamps=True, vad_filter=True)
    words, speech = [], []
    for seg in segments:
        speech.append([int(seg.start * 1000), int(seg.end * 1000)])
        for w in seg.words or []:
            for tok in tokens(w.word):
                words.append((tok, int(w.start * 1000), int(w.end * 1000)))
    return words, speech


def align(scenes, asr_words):
    """For each scene: (first word start, last word end) in ms, or None."""
    script, owner = [], []
    for i, scene in enumerate(scenes):
        toks = tokens(scene["narration"])
        script += toks
        owner += [i] * len(toks)

    matcher = difflib.SequenceMatcher(None, script, [w[0] for w in asr_words], autojunk=False)
    times = [None] * len(script)
    for a, b, size in matcher.get_matching_blocks():
        for k in range(size):
            times[a + k] = asr_words[b + k][1:]

    spans, words = [], []
    for i in range(len(scenes)):
        words.append([(script[j], times[j][0]) for j in range(len(script))
                      if owner[j] == i and times[j]])
        matched = [(j, times[j]) for j in range(len(script)) if owner[j] == i and times[j]]
        if not matched:
            spans.append(None)
            continue
        first_idx = owner.index(i)
        j, (start, _) = matched[0]
        # If the opening words weren't recognised, estimate ~350ms per word
        start -= (j - first_idx) * 350
        spans.append((max(0, start), matched[-1][1][1]))
    coverage = sum(t is not None for t in times) / max(len(script), 1)
    return spans, words, coverage


def scene_cuts(spans, total_ms):
    # Fill unmatched scenes by interpolating between neighbours
    known = [(i, s[0]) for i, s in enumerate(spans) if s]
    if not known:
        raise ValueError("could not match any of the script to the voiceover")
    starts = []
    for i, span in enumerate(spans):
        if span:
            starts.append(span[0])
            continue
        before = max((k for k in known if k[0] < i), default=(-1, 0))
        after = min((k for k in known if k[0] > i), default=(len(spans), total_ms))
        frac = (i - before[0]) / (after[0] - before[0])
        starts.append(int(before[1] + frac * (after[1] - before[1])))

    cuts = [0]
    for i in range(1, len(spans)):
        prev_end = spans[i - 1][1] if spans[i - 1] else starts[i] - LEAD_MS
        cut = max(starts[i] - LEAD_MS, min(prev_end, starts[i]))
        cuts.append(max(cut, cuts[-1] + MIN_SCENE_MS))  # enforce minimum length
    if total_ms - cuts[-1] < MIN_SCENE_MS:
        raise ValueError("voiceover ends too soon after the last scene starts")
    return cuts + [total_ms]


def main():
    parser = argparse.ArgumentParser(description="Sync scenes to a voiceover.")
    parser.add_argument("scenes", help="scenes.json from parse_script.py")
    parser.add_argument("voiceover", help="Voiceover audio, inside public/")
    parser.add_argument("-o", "--output", help="Output path (default: overwrite scenes file)")
    parser.add_argument("--model", default="base.en",
                        help="Whisper model: tiny.en, base.en (default), small.en, medium.en")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    rel = os.path.relpath(os.path.abspath(args.voiceover), os.path.abspath("public"))
    if rel.startswith(".."):
        print("Error: the voiceover must be inside public/ (e.g. public/audio/)", file=sys.stderr)
        sys.exit(1)

    with open(args.scenes, encoding="utf-8") as f:
        data = json.load(f)
    scenes = data["scenes"]

    total_ms = int(round(librosa.get_duration(path=args.voiceover) * 1000))
    print(f"Transcribing {args.voiceover} ({total_ms / 1000:.1f}s) with {args.model}...")
    asr_words, speech = transcribe(args.voiceover, args.model)
    spans, words, coverage = align(scenes, asr_words)
    print(f"Matched {coverage:.0%} of script words to the voiceover")
    if coverage < 0.6:
        print("Warning: low match - is this the right voiceover for this script?", file=sys.stderr)

    try:
        cuts = scene_cuts(spans, total_ms)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    for scene, span, start, end, scene_words in zip(scenes, spans, cuts, cuts[1:], words):
        scene["start_ms"], scene["end_ms"], scene["duration_ms"] = start, end, end - start
        # Spoken words with times relative to the scene start (for timed FX/text)
        scene["words"] = [[w, t - start] for w, t in scene_words]
        scene["speech_ms"] = list(span) if span else None
        scene["beats_ms"] = []
        if not span:
            print(f"  Warning: scene {scene['index']} '{scene['title']}' not found in the "
                  f"voiceover; timing estimated", file=sys.stderr)

    data["voiceover"] = {"path": args.voiceover, "file": rel.replace(os.sep, "/"),
                         "duration_ms": total_ms, "speech_ms": speech}
    data["audio"] = {"duration_ms": total_ms, "file": None}  # video length

    output = args.output or args.scenes
    with open(output, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    short = [s["index"] for s in scenes if s["speech_ms"]
             and s["speech_ms"][1] - s["speech_ms"][0] < MIN_SCENE_MS]
    print(f"{len(scenes)} scenes over {total_ms / 1000:.1f}s; "
          f"{len(short)} short lines held to {MIN_SCENE_MS / 1000:.0f}s: {short}")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
