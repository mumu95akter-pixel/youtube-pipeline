"""Freeze proxy for a pair of frames 0.7 s apart, measured the way the render is delivered:
both frames go through the workflow's encoder settings (h264 CRF 18, yuv420p), then the mean absolute
luma difference (0..1) is compared with freezedetect's noise floor (-60 dB = 0.001)."""
import json, sys, subprocess, tempfile, os
import numpy as np
from PIL import Image
d = sys.argv[1]; J = json.load(open("out/trump-plaza/freeze_spots.json"))
def enc_pair(p0, p1):
    with tempfile.TemporaryDirectory() as t:
        for i, p in enumerate((p0, p1)): Image.open(p).convert("RGB").save(f"{t}/{i}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", f"{t}/%d.png", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "30", f"{t}/v.mp4"], check=True)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{t}/v.mp4", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.uint8).reshape(2, 1080, 1920).astype(np.float32) / 255.0
    return float(np.mean(np.abs(a[0] - a[1])))
res = [enc_pair(f"{d}/f{f0}.png", f"{d}/f{f1}.png") for f0, f1 in J["pairs"]]
json.dump(res, open(f"{d}/diffs_h264.json", "w"))
th = 0.001
print(f"{d}: pass {sum(r > th for r in res)}/{len(res)} after h264 (diff > 0.001); min {min(res):.5f} median {sorted(res)[len(res)//2]:.5f} max {max(res):.5f}")
