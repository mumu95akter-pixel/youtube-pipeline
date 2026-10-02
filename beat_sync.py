"""Time scenes to an audio track and snap scene cuts to beats.

Scenes with [DURATION] keep that length as a target; the remaining audio time
is shared between the other scenes in proportion to their narration length.
Each cut is then moved to the nearest beat within SNAP_WINDOW_MS.

Usage:
    python beat_sync.py scenes.json audio.mp3 [-o synced.json]
"""
import argparse
import bisect
import json
import os
import sys

import librosa

from sync import get_beats_ms

SNAP_WINDOW_MS = 750
MIN_SCENE_MS = 1000


def ideal_durations(scenes, total_ms):
    fixed = sum(s["duration_ms"] for s in scenes if s["duration_ms"])
    flexible = [s for s in scenes if not s["duration_ms"]]
    remaining = total_ms - fixed

    if flexible and remaining < MIN_SCENE_MS * len(flexible):
        raise ValueError(
            f"fixed [DURATION]s add up to {fixed} ms, leaving too little of the "
            f"{total_ms} ms audio for {len(flexible)} other scene(s)"
        )
    if not flexible:
        # Every scene is fixed: scale them to fit the audio exactly
        scale = total_ms / fixed
        return [s["duration_ms"] * scale for s in scenes]

    weights = {id(s): max(len(s["narration"].split()), 1) for s in flexible}
    total_weight = sum(weights.values())
    return [
        s["duration_ms"] or remaining * weights[id(s)] / total_weight for s in scenes
    ]


def snap_to_beat(target, beats, low, high):
    """Nearest beat to target within the snap window and [low, high]."""
    i = bisect.bisect_left(beats, target)
    candidates = [
        b for b in beats[max(i - 1, 0): i + 1]
        if abs(b - target) <= SNAP_WINDOW_MS and low <= b <= high
    ]
    return min(candidates, key=lambda b: abs(b - target)) if candidates else target


def sync_scenes(scenes, beats, total_ms):
    durations = ideal_durations(scenes, total_ms)
    cuts, ideal, snapped = [0], 0.0, 0
    for n, duration in enumerate(durations[:-1]):
        ideal += duration
        scenes_left = len(scenes) - n - 1
        low = cuts[-1] + MIN_SCENE_MS
        high = total_ms - MIN_SCENE_MS * scenes_left
        cut = snap_to_beat(ideal, beats, low, high)
        snapped += cut != ideal
        cuts.append(int(round(cut)))
    cuts.append(total_ms)

    for scene, start, end in zip(scenes, cuts, cuts[1:]):
        scene["start_ms"] = start
        scene["end_ms"] = end
        scene["duration_ms"] = end - start
        # Beats inside the scene, relative to its start (for motion graphics)
        scene["beats_ms"] = [b - start for b in beats if start <= b < end]
    return snapped


def main():
    parser = argparse.ArgumentParser(description="Sync scene timing to audio beats.")
    parser.add_argument("scenes", help="scenes.json from parse_script.py")
    parser.add_argument("audio", help="Audio file (mp3, wav, m4a, ...)")
    parser.add_argument("-o", "--output", help="Output path (default: overwrite scenes file)")
    args = parser.parse_args()

    try:
        with open(args.scenes, encoding="utf-8") as f:
            data = json.load(f)
        total_ms = int(round(librosa.get_duration(path=args.audio) * 1000))
        tempo, beats = get_beats_ms(args.audio)
        snapped = sync_scenes(data["scenes"], beats, total_ms)
    except (OSError, ValueError, KeyError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    # Remotion loads audio with staticFile(), which needs a path inside public/
    rel = os.path.relpath(os.path.abspath(args.audio), os.path.abspath("public"))
    if rel.startswith(".."):
        rel = None
        print("Warning: audio is not inside public/, so the video will be silent. "
              "Move it to public/audio/.", file=sys.stderr)
    data["audio"] = {"path": args.audio, "file": rel and rel.replace(os.sep, "/"),
                     "duration_ms": total_ms, "tempo": round(tempo, 2), "beats_ms": beats}

    output = args.output or args.scenes
    with open(output, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Audio {total_ms} ms, {tempo:.1f} BPM, {len(beats)} beats; "
          f"{snapped}/{len(data['scenes']) - 1} cuts snapped to beats")
    for s in data["scenes"]:
        print(f"  #{s['index']} {s['title']:<24} {s['start_ms']:>7} -> {s['end_ms']:>7} ms "
              f"({s['duration_ms'] / 1000:.2f}s, {len(s['beats_ms'])} beats)")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
