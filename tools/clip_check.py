"""Every clip piece in public/data/slot_map.json as first / middle / last frame actually shown
(out/allison-mack/review/clipcheck_NN.jpg, 25 pieces per sheet). Catches chyrons/unsafe frames the
2-second scene sheets can skip."""
import io, json, os, subprocess
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = json.load(open(os.path.join(ROOT, "public", "data", "slot_map.json"), encoding="utf-8"))
OUT = os.path.join(ROOT, "out", "allison-mack", "review")
W, H, L = 300, 169, 330
f = ImageFont.truetype("arialbd.ttf", 15)
cs = [a for a in SM["assets"] if a["kind"] == "C"]
for n in range(0, len(cs), 25):
    part = cs[n:n + 25]
    im = Image.new("RGB", (L + 3 * (W + 4), len(part) * (H + 4)), (14, 17, 23))
    d = ImageDraw.Draw(im)
    for i, a in enumerate(part):
        y = i * (H + 4)
        d.text((6, y + 6), a["uid"], fill=(255, 220, 0), font=f)
        d.text((6, y + 28), a["key"], fill=(230, 230, 230), font=f)
        d.text((6, y + 50), f"src {a['in']:.2f}-{a['out']:.2f}s", fill=(180, 180, 180), font=f)
        for j, t in enumerate((a["offset"] + 0.03, a["offset"] + a["dur"] / 2, a["offset"] + a["dur"] - 0.05)):
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", os.path.join(ROOT, a["file"]), "-frames:v", "1",
                                "-vf", f"scale={W}:{H}", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
            try:
                im.paste(Image.open(io.BytesIO(r.stdout)), (L + j * (W + 4), y))
            except Exception:
                d.text((L + j * (W + 4) + 10, y + 70), "MISSING", fill=(255, 0, 0), font=f)
    p = os.path.join(OUT, f"clipcheck_{n // 25 + 1:02d}.jpg")
    im.save(p, quality=80)
    print(p, flush=True)
