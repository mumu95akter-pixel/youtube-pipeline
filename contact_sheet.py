"""Draw contact sheets of every scene's images and stock clips for review.

One row per scene: scene number, title and timing, then a thumbnail of each
image and a frame from each clip, labelled with its file name. Sheets are
written as JPGs, SCENES_PER_SHEET scenes each.

Usage:
    python contact_sheet.py scenes.json [-o out/contact] [--only 1,17]
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

THUMB_W, THUMB_H = 384, 216
LABEL_W = 330
PAD = 12
CAPTION_H = 26
SCENES_PER_SHEET = 10
BG, FG, MUTED, CLIP = (14, 17, 23), (240, 240, 240), (150, 160, 175), (215, 38, 46)


def font(size):
    for name in ("arialbd.ttf", "DejaVuSans-Bold.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def clip_frame(path, tmpdir):
    out = os.path.join(tmpdir, os.path.basename(path) + ".jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2", "-i", path, "-frames:v", "1", out],
                   check=False)
    return out if os.path.exists(out) else None


def thumb(path):
    img = Image.open(path).convert("RGB")
    # Crop to 16:9 like the video does (object-fit: cover)
    w, h = img.size
    target = THUMB_W / THUMB_H
    if w / h > target:
        nw = int(h * target)
        img = img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w / target)
        img = img.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    return img.resize((THUMB_W, THUMB_H))


def wrap(text, width):
    words, lines, line = text.split(), [], ""
    for w in words:
        if len(line) + len(w) + 1 > width:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    return lines + [line] if line else lines


def draw_sheet(scenes, tmpdir, path):
    cols = max(len(s.get("image_files", [])) + len(s.get("clip_files", [])) for s in scenes)
    cols = max(cols, 1)
    row_h = THUMB_H + CAPTION_H + PAD
    sheet = Image.new("RGB", (LABEL_W + cols * (THUMB_W + PAD) + PAD, PAD + len(scenes) * row_h), BG)
    d = ImageDraw.Draw(sheet)
    big, small = font(30), font(17)

    for r, s in enumerate(scenes):
        y = PAD + r * row_h
        d.text((PAD, y), f"#{s['index']:02d}", fill=CLIP, font=big)
        d.text((PAD + 70, y + 8), f"{s.get('start_ms', 0) / 1000:.0f}s-{s.get('end_ms', 0) / 1000:.0f}s",
               fill=MUTED, font=small)
        for k, line in enumerate(wrap(s["title"], 26)[:2]):
            d.text((PAD, y + 44 + k * 22), line, fill=FG, font=small)
        for k, line in enumerate(wrap(s.get("onscreen") or "", 34)[:6]):
            d.text((PAD, y + 96 + k * 20), line, fill=MUTED, font=font(14))

        media = [(m, False) for m in s.get("image_files", [])] + [(m, True) for m in s.get("clip_files", [])]
        for c, (m, is_clip) in enumerate(media):
            x = LABEL_W + c * (THUMB_W + PAD)
            src = os.path.join("public", m["file"])
            src = clip_frame(src, tmpdir) if is_clip else src
            try:
                sheet.paste(thumb(src), (x, y))
            except Exception:
                d.rectangle((x, y, x + THUMB_W, y + THUMB_H), outline=CLIP)
                d.text((x + 10, y + 10), "unreadable", fill=CLIP, font=small)
            if is_clip:
                d.rectangle((x, y, x + 74, y + 26), fill=CLIP)
                d.text((x + 8, y + 3), "VIDEO", fill=FG, font=small)
            name = m["file"].split("/", 2)[-1]
            d.text((x, y + THUMB_H + 4), name, fill=FG if not is_clip else CLIP, font=small)
    sheet.save(path, quality=88)


def main():
    parser = argparse.ArgumentParser(description="Contact sheets of scene media.")
    parser.add_argument("scenes", help="scenes.json after image_search / stock_video")
    parser.add_argument("-o", "--output", default="out/contact", help="Output path prefix")
    parser.add_argument("--only", help="Comma-separated scene numbers to include")
    args = parser.parse_args()

    with open(args.scenes, encoding="utf-8") as f:
        scenes = json.load(f)["scenes"]
    if args.only:
        only = {int(n) for n in args.only.split(",")}
        scenes = [s for s in scenes if s["index"] in only]
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        for n in range(0, len(scenes), SCENES_PER_SHEET):
            path = f"{args.output}-{n // SCENES_PER_SHEET + 1}.jpg"
            draw_sheet(scenes[n:n + SCENES_PER_SHEET], tmpdir, path)
            print(f"Wrote {path}")


if __name__ == "__main__":
    sys.exit(main())
