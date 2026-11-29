"""Two-pass EBU R128 loudnorm (linear) -> public/audio/aa_n/: adult-actresses VO scenes and Case B music beds at -16 LUFS, TP -1.5. Originals untouched."""
import os; os.makedirs("public/audio/aa_n", exist_ok=True)
import subprocess, json, glob, os, re
def measure(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    return json.loads(r[r.rindex("{"):r.rindex("}") + 1])
for f in sorted(glob.glob("public/audio/scene_*.wav") + glob.glob("public/audio/[01][0-9]_*.mp3")):
    b = os.path.basename(f); out = f"public/audio/aa_n/{b[:-4]}.{'wav' if b.endswith('.wav') else 'mp3'}"
    if os.path.exists(out): continue
    m = measure(f)
    af = f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    enc = ["-c:a", "pcm_s16le", "-ar", "48000"] if out.endswith(".wav") else ["-c:a", "libmp3lame", "-b:a", "256k", "-ar", "48000"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, "-af", af, *enc, out], check=True)
    n = measure(out); print(b, "in", m["input_i"], "->", n["input_i"], "LUFS TP", n["input_tp"], "linear" if m.get("normalization_type") == "linear" else m.get("normalization_type"), flush=True)
