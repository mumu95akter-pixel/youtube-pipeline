"""Cut every clip piece (kind C) of public/data/slot_map.json from its window file, ONE at a time.
out/allison-mack/windows/<key>.mp4 (window starts at source 0) -> public/clips/sceneNN_<key>_<uid>.mp4
Re-encoded with B2 settings, muted, 0.5 s handles each side (clamped to the window), chyron/ticker
crops baked in (from clip_review.md). Each output is checked with ffprobe (h264, yuv420p, 30/1, 1920x1080).
Writes public/data/clips.json: uid -> {file, key, in, out, offset (s into the file where 'in' sits), dur, crop}.
Usage: python tools/cut_clips.py [max_items]
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = json.load(open(os.path.join(ROOT, "public", "data", "slot_map.json"), encoding="utf-8"))
WIN = os.path.join(ROOT, "out", "allison-mack", "windows")
OUTD = os.path.join(ROOT, "public", "clips")
OUTJ = os.path.join(ROOT, "public", "data", "clips.json")
HANDLE = 0.5

# key -> (fraction of the frame kept, anchor). top = keep the top part (drops tickers/chyrons/captions).
CROP = {
    "s10_plea_access": (0.667, "top"),      # chyron covers the bottom third
    "s10_plea_fox": (0.667, "top"),         # subtitle captions, bottom third
    "s05_watson_access": (0.667, "top"),    # "charged with..." chyrons
    "s01_cbsny_sentencing": (0.80, "top"),  # CBS ticker
    "s11_sentenced_cbsny": (0.80, "top"),   # ticker on every frame
    "s11_sentenced_wnyt": (0.80, "top"),    # "Sentenced to 3 Years" strap
    "s09_mexico_cbs": (0.75, "top"),        # "...branded them" chyron
    "s12_silence_abc7": (0.76, "top"),      # "...NXIVM CULT" chyron
    "s11_released_forbes": (0.68, "top"),   # captions start at ~71% height (0.82/0.74 still showed them)
    "s04_kreuk_cbc_recap": (0.80, "top"),   # CBC badge bottom-left, lower thirds
    "s13_married_e": (0.85, "top"),         # "MACK MARRIES" strap
    "s11_released_usat": (0.85, "top"),     # headline strap
    "s10_plea_ap": (0.85, "bottom"),        # AP bug top-right
    "s10_120y_wnyt": (0.85, "top"),         # WNYT lower thirds
    "s08_2020_abc": (0.85, "top"),          # ABC lower thirds
    "s04_kreuk_denial": (0.85, "top"),      # Complex captions
    "s11_nsalzman_cbsny": (0.90, "top"),    # CBS weather ticker
}


# Source ranges that must never be inside a cut file, not even in the hidden handles (S2/S3/S1, checked on 1 fps tiles).
UNSAFE = {
    "s11_sentenced_cbsny": [(44.0, 56.5), (71.0, 92.1)],  # Jessica Joan + her sketch; CONVICTED card, archive, DOS/collateral, MASTERS/SLAVES, brands, Maxwell/Epstein card
    "s04_kreuk_ie": [(31.9, 35.0)],
    "s09_mexico_cbs": [(0.0, 3.9), (18.1, 40.0)],          # CBS anchors; "KEITH RANIERE CONVERSATIONS" footage (user: never use)
    "s09_arrest_thr": [(28.95, 35.9)],                      # Donoghue "exploited, both sexually..." quote card (user: trim)                        # scar shot
    "s08_edmondson_ie": [(0.0, 18.95), (29.0, 31.9), (37.0, 47.5), (54.4, 55.9)],  # scar/brand/"I WAS BRANDED", Raniere, symbol + device demo + host, host
}


def clamp(key, c0, c1, a_in, a_out):
    for u0, u1 in UNSAFE.get(key, []):
        if a_in < u1 and u0 < a_out:
            raise SystemExit(f"{key} {a_in}-{a_out} overlaps unsafe {u0}-{u1}")
        if u1 <= a_in:
            c0 = max(c0, u1)
        if u0 >= a_out:
            c1 = min(c1, u0)
    return c0, c1


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(r.stderr[-800:])
    return r.stdout


def vf(key):
    k, anchor = CROP.get(key, (1.0, "top"))
    pre = ""
    if k < 1.0:
        y = "0" if anchor == "top" else f"ih-ih*{k}"
        pre = f"crop=trunc(iw*{k}/2)*2:trunc(ih*{k}/2)*2:(iw-iw*{k})/2:{y},"
    return (pre + "fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
            "setsar=1,format=yuv420p")


def main():
    lim = int(sys.argv[1]) if len(sys.argv) > 1 else 999
    os.makedirs(OUTD, exist_ok=True)
    meta = json.load(open(os.path.join(ROOT, "out", "allison-mack", "clip_meta.json"), encoding="utf-8"))
    out = json.load(open(OUTJ, encoding="utf-8")) if os.path.exists(OUTJ) else {}
    n = 0
    for a in [x for x in SM["assets"] if x["kind"] == "C"]:
        uid, key = a["uid"], a["key"]
        name = f"scene{uid[:2]}_{key}_{uid.replace('.', '_')}.mp4"
        rel = f"public/clips/{name}"
        if uid in out and out[uid]["in"] == a["in"] and out[uid]["out"] == a["out"] and os.path.exists(os.path.join(ROOT, rel))                 and key not in UNSAFE:
            continue
        if n >= lim:
            break
        n += 1
        w0, w1 = meta[key]["window"]
        c0 = max(w0, a["in"] - HANDLE)
        c1 = min(w1, a["out"] + HANDLE)
        c0, c1 = clamp(key, c0, c1, a["in"], a["out"])
        src = os.path.join(WIN, f"{key}.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{c0:.3f}", "-i", src, "-t", f"{c1 - c0:.3f}", "-vf", vf(key),
             "-c:v", "libx264", "-crf", "18", "-r", "30", "-g", "30", "-keyint_min", "30", "-sc_threshold", "0",
             "-movflags", "+faststart", "-an", os.path.join(ROOT, rel)])
        pr = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                             "stream=codec_name,pix_fmt,r_frame_rate,width,height:format=duration", "-of", "json",
                             os.path.join(ROOT, rel)]))
        s = pr["streams"][0]
        dur = float(pr["format"]["duration"])
        ok = (s["codec_name"], s["pix_fmt"], s["r_frame_rate"], s["width"], s["height"]) == ("h264", "yuv420p", "30/1", 1920, 1080)
        ok = ok and dur + 0.05 >= (a["in"] - c0) + a["dur"]
        out[uid] = {"file": rel, "key": key, "in": a["in"], "out": a["out"], "offset": round(a["in"] - c0, 3),
                    "dur": round(dur, 3), "crop": CROP.get(key), "verify": "OK" if ok else f"BAD {s} dur {dur}"}
        json.dump(out, open(OUTJ, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"[{uid}] {key} {a['in']}-{a['out']} -> {name} {out[uid]['verify']}", flush=True)
    left = sum(1 for x in SM["assets"] if x["kind"] == "C" and x["uid"] not in out)
    print(f"done; {left} left")


if __name__ == "__main__":
    main()
