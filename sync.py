"""Detect beat timestamps in an audio file.

Usage:
    python sync.py <audio_file> [-o beats.json]

Prints JSON: {"tempo": <bpm>, "beats": [<ms>, ...]}
"""
import argparse
import json
import sys

import librosa
import numpy as np


def get_beats_ms(audio_path):
    y, sr = librosa.load(audio_path, sr=None, mono=True)
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr)
    tempo = float(np.atleast_1d(tempo)[0])
    return tempo, [int(round(t * 1000)) for t in beat_times]


def main():
    parser = argparse.ArgumentParser(description="Return beat timestamps (ms) for an audio file.")
    parser.add_argument("audio", help="Path to audio file (mp3, wav, m4a, ...)")
    parser.add_argument("-o", "--output", help="Optional path to write JSON output")
    args = parser.parse_args()

    try:
        tempo, beats = get_beats_ms(args.audio)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    result = json.dumps({"tempo": round(tempo, 2), "beats": beats})
    if args.output:
        with open(args.output, "w") as f:
            f.write(result)
    print(result)


if __name__ == "__main__":
    main()
