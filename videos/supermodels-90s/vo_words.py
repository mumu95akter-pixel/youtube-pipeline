"""Step 2 + final VO check: Whisper (medium.en, word timestamps, VAD) on every FINAL file
public/audio/vo_norm/scene_NN.wav -> public/data/vo_words.json, and vo_check_final.md (each file vs script v4).

Timeline: scenes back to back, 0.5 s gaps; 0.8 s before scene_02 (Era 1 hit); 2.0 s before scene_41
(the "Era four" line wasn't recorded: the era card plays in this pause). frame = round(sec * 30).
Cache: public/data/asr/scene_NN.json (delete one to redo it).

    py -3.14 videos/supermodels-90s/vo_words.py
"""
import json
import subprocess
import sys
from pathlib import Path

import librosa
from faster_whisper import WhisperModel

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vo_split as V  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "public/audio/vo_norm"
CACHE = ROOT / "public/data/asr"
DATA = ROOT / "public/data"
FPS = 30
GAP = 0.5
GAPS = {"scene_02": 0.8, "scene_41": 2.0}

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(p)], capture_output=True, text=True).stdout)


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    files = sorted(SRC.glob("scene_*.wav"))
    assert len(files) == 52, len(files)
    model = None
    per = {}
    for f in files:
        c = CACHE / f"{f.stem}.json"
        if not c.exists():
            if model is None:
                model = WhisperModel("medium.en", device="cpu", compute_type="int8")
            audio, _ = librosa.load(str(f), sr=16000, mono=True)
            segs, _ = model.transcribe(audio, language="en", word_timestamps=True, vad_filter=True, beam_size=5,
                                       condition_on_previous_text=False)
            ws = [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
                  for s in segs for w in (s.words or [])]
            c.write_text(json.dumps(ws, ensure_ascii=False), encoding="utf-8")
            print(f"{f.stem}: {len(ws)} words", flush=True)
        per[f.stem] = json.loads(c.read_text(encoding="utf-8"))

    scenes, header = V.parse(V.SCRIPT)
    out, sc_meta, t = [], [], 0.0
    for i, f in enumerate(files):
        k = f.stem
        if i:
            t += GAPS.get(k, GAP)
        d = dur(f)
        sc_meta.append({"scene": k, "title": scenes[k]["title"], "start": round(t, 3), "dur": round(d, 3),
                        "frame": round(t * FPS), "frames": round(d * FPS)})
        for w in per[k]:
            out.append({"scene": k, "word": w["word"], "start": w["start"], "end": w["end"],
                        "gstart": round(t + w["start"], 3), "gend": round(t + w["end"], 3),
                        "frame": round((t + w["start"]) * FPS)})
        t += d
    total = t
    (DATA / "vo_words.json").write_text(json.dumps({"fps": FPS, "total_sec": round(total, 3),
                                                    "total_frames": round(total * FPS), "scenes": sc_meta,
                                                    "words": out}, ensure_ascii=False, indent=0), encoding="utf-8")

    # final check, file by file
    stoks = [t_ for k in scenes for t_ in V.norm_words(scenes[k]["text"])]
    hdr = set(V.norm_words(header)) - set(stoks)
    rows, bad = [], []
    for m in sc_meta:
        k = m["scene"]
        c = V.scene_check(V.norm_words(scenes[k]["text"]), per[k], hdr, 0.0)
        probs = []
        if c["miss"]:
            probs.append("missing")
        if c["extra"]:
            probs.append("extra")
        if c["retakes"]:
            probs.append("retake?")
        if c["wpm"] and not 120 <= c["wpm"] <= 210:
            probs.append(f"wpm {c['wpm']:.0f}")
        if probs:
            bad.append(k)
        rows.append(f"| {k} | {', '.join(probs) or 'OK'} | {c['n']} | {c['pct']:.1f} | "
                    f"{'<br>'.join(chr(34) + x + chr(34) for x in c['miss'])} | {'<br>'.join(c['extra'])} | "
                    f"{m['dur']:.1f} | {c['wpm']:.0f} | {', '.join(c['sil'])} |")
    rows.sort(key=lambda r: "| OK |" in r)
    ov = json.loads((DATA / "vo_overrides.json").read_text(encoding="utf-8"))
    md = ["# vo_check_final.md: the 52 FINAL files (public/audio/vo_norm) vs script v4", "",
          "Each file transcribed on its own (faster-whisper medium.en, VAD). Sources: v2.wav for 49 scenes; "
          "scene_08, scene_36, scene_40 from v1.wav (user decision), loudness-matched. "
          "scene_01: false start \"Number one, Anna Bayle.\" removed (said again properly in scene_02).", "",
          "Accepted by the user: scene_41 has no spoken \"Era four...\" line; the era card shows "
          "\"Era four. The late-nineties breakouts.\" as text in a 2.0 s pause before it.", "",
          "| scene | problems | words in script | match % | MISSING | EXTRA | seconds | wpm | silences > 1.5 s |",
          "|---|---|---|---|---|---|---|---|---|", *rows, "",
          f"Timeline: {total:.3f} s = {round(total * FPS)} frames at 30 fps (gaps 0.5 s; 0.8 s before scene_02; "
          f"2.0 s before scene_41).", "", "Overrides: " + json.dumps(ov, ensure_ascii=False)]
    (DATA / "vo_check_final.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"total {total:.2f}s ({round(total * FPS)} frames), {len(out)} words; problem scenes: {bad or 'none'}")


if __name__ == "__main__":
    main()
