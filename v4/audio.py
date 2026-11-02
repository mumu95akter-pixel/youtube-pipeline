"""Loudness-normalise VO scenes (-16 LUFS, -1.5 dBTP) and music beds (-16 LUFS, so a 'percent' cue means
that fraction of a VO-loud track) with 2-pass linear loudnorm. Writes public/audio/v4_*.
Usage: python v4/audio.py [name ...]"""
import json, os, re, subprocess, sys
A = "public/audio/"
JOBS = {f"scene_0{n}": (A + f"scene_0{n}.wav", A + f"v4_scene_0{n}.wav", -1.5) for n in range(1, 8)}
JOBS.update({"music_groove": (A + "music_groove.mp3", A + "v4_music_groove.mp3", -1.5), "music_sly": (A + "music_sly.mp3", A + "v4_music_sly.mp3", -1.5),
             "music_calm": (A + "music_calm.mp3", A + "v4_music_calm.mp3", -1.5), "sting": (A + "sfx_cartoon.mp3", A + "v4_sting.mp3", -1.5)})
only = set(sys.argv[1:]); res = {}
for k, (src, dst, tp) in JOBS.items():
    if only and k not in only: continue
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", src, "-af", f"loudnorm=I=-16:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S).group(0))
    af = (f"loudnorm=I=-16:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    extra = ["-ar", "48000"] + (["-b:a", "192k"] if dst.endswith(".mp3") else [])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", af, *extra, dst], check=True)
    r2 = subprocess.run(["ffmpeg", "-v", "info", "-i", dst, "-af", "loudnorm=I=-16:TP=-1.5:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    o = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r2.stderr, re.S).group(0))
    res[k] = {"before_lufs": float(m["input_i"]), "after_lufs": float(o["input_i"]), "after_tp": float(o["input_tp"])}
    print(k, res[k], flush=True)
p = "v4/loudness_audio.json"; old = json.load(open(p)) if os.path.exists(p) else {}; old.update(res); json.dump(old, open(p, "w"), indent=1)
