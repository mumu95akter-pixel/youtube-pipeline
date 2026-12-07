"""Two-pass loudnorm of the VO scene WAVs: -16 LUFS integrated, -1.5 dBTP, 48 kHz for the edit.

Reads  public/audio/vo/scene_NN.wav   (raw Gemini output, 24 kHz, untouched)
Writes public/audio/vo48/scene_NN.wav (normalized, 48 kHz mono s16)
Appends/updates public/data/vo_loudness.md

    python tools/norm_vo.py                  # every scene WAV present
    python tools/norm_vo.py --scenes 09,10
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "public" / "audio" / "vo"
DST = ROOT / "public" / "audio" / "vo48"
REPORT = ROOT / "public" / "data" / "vo_loudness.md"
I, TP, LRA = -16.0, -1.5, 11.0


def loudnorm_json(args):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args, "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.findall(r"\{[^{}]*\}", p.stderr, re.S)
    if not m:
        raise RuntimeError(p.stderr[-1500:])
    return json.loads(m[-1])


def measure(path):
    return loudnorm_json(["-i", str(path), "-af", f"loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json"])


def normalize(src, dst):
    m = measure(src)
    af = (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
          f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
          f":offset={m['target_offset']}:linear=true:print_format=json")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", str(src), "-af", af,
                    "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(dst)], check=True)
    after = measure(dst)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", str(dst)], capture_output=True, text=True).stdout)
    return m, after, dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenes")
    a = ap.parse_args()
    files = sorted(SRC.glob("scene_*.wav"))
    if a.scenes:
        want = {s.strip().zfill(2) for s in a.scenes.split(",")}
        files = [f for f in files if f.stem[-2:] in want]
    rows = {}
    if REPORT.exists():
        for line in REPORT.read_text(encoding="utf-8").splitlines():
            mm = re.match(r"\|\s*scene_(\d\d)\s*\|", line)
            if mm:
                rows[mm.group(1)] = line
    for f in files:
        before, after, dur = normalize(f, DST / f.name)
        ok = abs(float(after["input_i"]) + 16) <= 0.5 and float(after["input_tp"]) <= -1.0
        rows[f.stem[-2:]] = (f"| {f.stem} | {dur:.2f} | {before['input_i']} | {before['input_tp']} | "
                             f"{after['input_i']} | {after['input_tp']} | {after['input_lra']} | "
                             f"{'ok' if ok else 'CHECK'} |")
        print(rows[f.stem[-2:]], flush=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join([
        f"# VO loudness (target {I} LUFS, {TP} dBTP, 48 kHz)", "",
        "| scene | sec | in LUFS | in dBTP | out LUFS | out dBTP | out LRA | status |",
        "|---|---|---|---|---|---|---|---|", *[rows[k] for k in sorted(rows)]]) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
