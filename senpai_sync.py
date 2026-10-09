"""Time the Senpai intro to its voiceover and write renders/senpai-intro.json.

Scenes follow where the voice is actually spoken (word times from
faster-whisper); the video is padded to 36s with a logo hold. Also:
  - cuts: image/clip slots per scene, snapped to word starts
  - pixelated copies of the scene-1 photos (celebrity faces are obscured)
  - music offset so a strong beat lands exactly on "Senpai"

Usage: python senpai_sync.py out/senpai.json renders/senpai-intro.json
"""
import json
import os
import re
import sys

import librosa
import numpy as np
from PIL import Image, ImageFilter

import voice_sync

VOICE = "audio/v1.mp3"
MUSIC = "audio/music.mp3"
TOTAL_MS = 36000
UNCERTAIN = {"scene-03/img-03", "scene-03/img-04", "scene-03/img-12"}  # no name tags
ASSETS = "assets/senpai"


def word_time(words, tok, nth=0):
    hits = [w for w in words if w[0] == tok]
    return hits[nth][1]


def snap(t, starts, tol):
    near = min(starts, key=lambda s: abs(s - t))
    return near if abs(near - t) <= tol else t


def pixelate(src, dst, block=34):
    img = Image.open(src).convert("RGB")
    img.thumbnail((1920, 1080))
    w, h = img.size
    small = img.resize((max(1, w // block), max(1, h // block)), Image.BILINEAR)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    small.resize((w, h), Image.NEAREST).save(dst, quality=88)


def celeb_label(query):
    q = re.sub(r"\b(red carpet|premiere|childhood photo|paparazzi|fans|concert|grammys|young|magazine cover)\b", "", query, flags=re.I).strip()
    return q if q and q[0].isupper() else None


def slots(scene_items, start, end, step, starts, tol):
    n = len(scene_items)
    edges = [start]
    for k in range(1, n):
        edges.append(snap(start + k * step, starts, tol))
    edges.append(end)
    out = []
    for k, item in enumerate(scene_items):
        out.append({**item, "start_ms": edges[k], "end_ms": edges[k + 1]})
    return out


def main():
    src, dst = sys.argv[1], sys.argv[2]
    data = json.load(open(src, encoding="utf-8"))
    cache = "out/senpai-words.json"
    if os.path.exists(cache):
        words, speech = json.load(open(cache))
    else:
        words, speech = voice_sync.transcribe(os.path.join("public", VOICE), "base.en")
        json.dump([words, speech], open(cache, "w"))
    starts = [w[1] for w in words]

    senpai = word_time(words, "senpai")
    bounds = [0, word_time(words, "i'm") - 250, word_time(words, "here") - 100,
              word_time(words, "and", 2) - 250, word_time(words, "so") - 250, TOTAL_MS]
    print("bounds", bounds, "senpai", senpai)
    for i, s in enumerate(data["scenes"]):
        s["start_ms"], s["end_ms"] = bounds[i], bounds[i + 1]
        s["duration_ms"] = bounds[i + 1] - bounds[i]

    def items(scene, kinds=("image", "video"), limit=None, order=None):
        out = []
        for im in scene.get("image_files", []):
            if not os.path.exists(os.path.join("public", im["file"])):
                continue  # rejected in review
            stem = im["file"].split("/senpai/")[-1].rsplit(".", 1)[0]
            out.append({"type": "image", "file": im["file"], "query": im["query"],
                        "label": None if stem in UNCERTAIN else celeb_label(im["query"]),
                        "old": bool(re.search(r"childhood|young", im["query"], re.I))})
        return out

    # Scene 1: 0.5s cuts, 10 slots (9 photos + 1 stock clip), faces pixelated
    s1 = data["scenes"][0]
    photos = items(s1)[:9]
    for p in photos:
        px = p["file"].replace("/scene-01/", "/scene-01/px/").rsplit(".", 1)[0] + ".jpg"
        pixelate(os.path.join("public", p["file"]), os.path.join("public", px))
        p["pixelated"] = px
    clip = s1["clip_files"][0]
    seq = photos[:8] + [{"type": "video", "file": clip["file"]}] + photos[8:9]
    s1["cuts"] = slots(seq, 0, bounds[1], 500, starts, 120)

    # Scene 3: ~1s per slot (7 photos + 1 stock), whip pans between
    s3 = data["scenes"][2]
    ph = [p for p in items(s3)]
    named = [p for p in ph if p["label"]] + [p for p in ph if not p["label"]]
    pick = sorted(ph, key=lambda p: ph.index(p))
    seq3 = pick[:4] + [{"type": "video", "file": s3["clip_files"][0]["file"]}] + pick[4:7]
    s3["cuts"] = slots(seq3, bounds[2], bounds[3], 1000, starts, 280)

    # Scene 4: slow, ~1.1s each
    s4 = data["scenes"][3]
    ph4 = items(s4)
    seq4 = ph4[:3] + [{"type": "video", "file": s4["clip_files"][0]["file"]}] + ph4[3:4]
    s4["cuts"] = slots(seq4, bounds[3], bounds[4], 1100, starts, 300)

    # Key moments (ms, absolute)
    data["moments"] = {
        "senpai": senpai,
        "amuse": word_time(words, "amuse"),
        "latest": word_time(words, "latest"),
        "real": word_time(words, "real"),
        "facts": word_time(words, "facts"),
        "face": word_time(words, "face"),
        "shy": word_time(words, "shy"),
        "subscribe": word_time(words, "subscribe"),
        "trust": word_time(words, "trust"),
        "voice_end": int(librosa.get_duration(path=os.path.join("public", VOICE)) * 1000),
        "cta_words": [[w[0], w[1]] for w in words if w[1] >= word_time(words, "next")],
    }

    # Music: pick the start offset so a strong beat lands on "Senpai"
    y, sr = librosa.load(os.path.join("public", MUSIC), sr=22050)
    dur = len(y) / sr
    env = librosa.onset.onset_strength(y=y, sr=sr)
    _, beats = librosa.beat.beat_track(onset_envelope=env, sr=sr)
    bt = librosa.frames_to_time(beats, sr=sr)
    cands = [(env[b], t - senpai / 1000) for b, t in zip(beats, bt)
             if 0 <= t - senpai / 1000 <= dur - TOTAL_MS / 1000]
    score, offset = max(cands)
    print(f"music offset {offset:.3f}s (beat strength {score:.1f}), track {dur:.1f}s")
    data["music"] = {"file": MUSIC, "duration_ms": int(dur * 1000), "start_offset_ms": int(offset * 1000),
                     "title": "music.mp3 - YouTube Audio Library (track title/artist not provided)"}
    data["voiceover"] = {"file": VOICE, "duration_ms": data["moments"]["voice_end"], "speech_ms": speech}
    data["audio"] = {"file": None, "duration_ms": TOTAL_MS}
    data["words"] = [[w[0], w[1]] for w in words]
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    for sc in data["scenes"]:  # drop rejected entries so credits match what is used
        sc["image_files"] = [i for i in sc.get("image_files", []) if os.path.exists(os.path.join("public", i["file"]))]
    json.dump(data, open(dst, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    for i in (0, 2, 3):
        print(i + 1, [(round(c["start_ms"] / 1000, 2), c["file"].split("/")[-1]) for c in data["scenes"][i]["cuts"]])


if __name__ == "__main__":
    main()
