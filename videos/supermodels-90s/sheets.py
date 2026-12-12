"""Review package: one contact sheet per scene (a still every 2 s, timecode + spoken words under each) -> out/supermodels-90s/sheets/scene_NN.jpg"""
import glob, json, os, re
from PIL import Image, ImageDraw, ImageFont
O = "out/supermodels-90s"; os.makedirs(f"{O}/sheets", exist_ok=True)
W = json.load(open("public/data/vo_words.json", encoding="utf-8"))["words"]
SM = json.load(open(f"{O}/slot_map.json", encoding="utf-8"))
try: FT = ImageFont.truetype("arial.ttf", 15); FB = ImageFont.truetype("arialbd.ttf", 26)
except Exception: FT = FB = ImageFont.load_default()
by = {}
for f in sorted(glob.glob(f"{O}/stills/sc*.jpg")):
    m = re.match(r"sc(\d\d)_(\d+)\.jpg", os.path.basename(f)); by.setdefault(m.group(1), []).append((int(m.group(2)), f))
TW, TH, COLS = 400, 225, 5
for sc, L in sorted(by.items()):
    L.sort()
    rows = (len(L) + COLS - 1) // COLS; o = Image.new("RGB", (COLS * (TW + 8) + 8, 50 + rows * (TH + 62)), (18, 18, 18)); d = ImageDraw.Draw(o)
    d.text((10, 10), f"Scene {sc} — {len(L)} frames, one every 2 s", fill=(255, 210, 90), font=FB)
    for i, (fr, f) in enumerate(L):
        im = Image.open(f); im.thumbnail((TW, TH)); x, y = 8 + (i % COLS) * (TW + 8), 50 + (i // COLS) * (TH + 62); o.paste(im, (x, y))
        ws = " ".join(w["word"] for w in W if fr - 30 <= w["frame"] < fr + 30)
        slot = next((s for s in SM if s["startF"] <= fr < s["endF"]), {})
        d.text((x, y + TH + 2), f"{fr // 30 // 60}:{fr // 30 % 60:02d}  {slot.get('id', '')}  {str(slot.get('asset', ''))[-38:]}", fill=(150, 200, 255), font=FT)
        d.text((x, y + TH + 20), ws[:58], fill=(230, 230, 230), font=FT); d.text((x, y + TH + 38), ws[58:116], fill=(230, 230, 230), font=FT)
    o.save(f"{O}/sheets/scene_{sc}.jpg", quality=82)
print(len(by), "sheets")
