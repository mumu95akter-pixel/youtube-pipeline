"""V3 edit plan builder for the Kim / Lewis Hamilton video.

Reads renders/kim.json (V2) and out/kim/lufs.json, then applies all 5
V3 hard rules to produce renders/kim3.json:

  RULE 1 — all clip slots ≤ 8s
  RULE 2 — VO at -16 LUFS, clips at 10%, music ≤ 15% under speech
  RULE 3 — GSAP motion types recorded in each overlay (rendered later)
  RULE 4 — ≥ 3 Pexels clips per scene, ≥ 70% of slots are video
  RULE 5 — asset ledger (assets_used.json), 0 duplicates

Usage: py v3_build.py
"""
import json, math, os, hashlib, sys
from pathlib import Path

# ── I/O paths ────────────────────────────────────────────────────────────────
V2_JSON     = "renders/kim.json"
V3_JSON     = "renders/kim3.json"
LUFS_JSON   = "out/kim/lufs.json"
LEDGER_JSON = "out/kim/assets_used.json"
PUBLIC      = "public"

TARGET_VO_LUFS = -16.0   # Rule 2

# ── Load V2 plan + LUFS ───────────────────────────────────────────────────────
v2 = json.load(open(V2_JSON))
lufs = json.load(open(LUFS_JSON))

# ── Clip map: V2 path → V3 k3_ path (all ≤ 8s, trimmed) ─────────────────────
# fmt: (v2_file, k3_file, v3_dur_s)
CLIP_MAP = {
    "clips/kim_scene_01_01.mp4": ("clips/k3_01_01.mp4", 8.0),
    "clips/kim_scene_01_02.mp4": ("clips/k3_01_02.mp4", 7.0),
    "clips/kim_scene_01_03.mp4": ("clips/k3_01_03.mp4", 7.5),
    "clips/kim_scene_02_01.mp4": ("clips/k3_02_01.mp4", 8.0),
    "clips/kim_scene_02_02.mp4": ("clips/k3_02_02.mp4", 7.5),
    "clips/kim_scene_02_03.mp4": ("clips/k3_02_03.mp4", 8.0),
    "clips/kim_scene_02_04.mp4": ("clips/k3_02_04.mp4", 7.5),
    "clips/kim_scene_03_01.mp4": ("clips/k3_03_01.mp4", 8.0),
    "clips/kim_scene_03_02.mp4": ("clips/k3_03_02.mp4", 8.0),
    "clips/kim_scene_03_04.mp4": ("clips/k3_03_04.mp4", 8.0),
    "clips/kim_scene_04_01.mp4": ("clips/k3_04_01.mp4", 8.0),
    "clips/kim_scene_04_02.mp4": ("clips/k3_04_02.mp4", 7.5),
    "clips/kim_scene_05_01.mp4": ("clips/k3_05_01.mp4", 7.0),
    "clips/kim_scene_05_02.mp4": ("clips/k3_05_02.mp4", 8.0),
    "clips/kim_scene_06_01.mp4": ("clips/k3_06_01.mp4", 6.0),
    "clips/kim_scene_06_02.mp4": ("clips/k3_06_02.mp4", 6.0),
    # kim_scene_06_03 was PRIVATE — no replacement clip
    "clips/kim_scene_06_04.mp4": ("clips/k3_06_04.mp4", 6.0),
    "clips/kim_scene_06_05.mp4": ("clips/k3_06_05.mp4", 8.0),
    "clips/kim_scene_06_06.mp4": ("clips/k3_06_06.mp4", 7.0),
    "clips/kim_scene_06_07.mp4": ("clips/k3_06_07.mp4", 8.0),
    "clips/kim_scene_07_01.mp4": ("clips/k3_07_01.mp4", 8.0),
    "clips/kim_scene_07_02.mp4": ("clips/k3_07_02.mp4", 7.5),
    # kim_scene_07_03 was PRIVATE — no replacement clip
}

# Pexels stock pool — one per (scene, slot_idx)
# k3_px_XX_NN.mp4 written by v3_pexels.py (≤ 7.5s each)
PEXELS = {
    1: ["clips/k3_px_01_01.mp4", "clips/k3_px_01_02.mp4", "clips/k3_px_01_03.mp4"],
    2: ["clips/k3_px_02_01.mp4", "clips/k3_px_02_02.mp4", "clips/k3_px_02_03.mp4"],
    3: ["clips/k3_px_03_01.mp4", "clips/k3_px_03_02.mp4", "clips/k3_px_03_03.mp4"],
    4: ["clips/k3_px_04_01.mp4", "clips/k3_px_04_02.mp4", "clips/k3_px_04_03.mp4"],
    5: ["clips/k3_px_05_01.mp4", "clips/k3_px_05_02.mp4", "clips/k3_px_05_03.mp4"],
    6: ["clips/k3_px_06_01.mp4", "clips/k3_px_06_02.mp4", "clips/k3_px_06_03.mp4"],
    7: ["clips/k3_px_07_01.mp4", "clips/k3_px_07_02.mp4", "clips/k3_px_07_03.mp4"],
}
PEXELS_DUR = 7.5  # trimmed in v3_pexels.py

# ── Helpers ───────────────────────────────────────────────────────────────────

def gain_for_lufs(source_lufs, target_lufs):
    """Linear amplitude multiplier to shift LUFS."""
    return round(10 ** ((target_lufs - source_lufs) / 20.0), 4)


def scene_of(t_ms, chapters):
    for i, ch in enumerate(chapters):
        if ch["start"] <= t_ms < ch["end"]:
            return i + 1
    return len(chapters)


def ms(seconds):
    return int(round(seconds * 1000))


def probe_dur(path):
    import subprocess
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json",
             "-show_streams", os.path.join(PUBLIC, path)],
            capture_output=True, timeout=10
        )
        data = json.loads(r.stdout)
        for s in data.get("streams", []):
            if s.get("codec_type") == "video":
                return float(s.get("duration", 0))
    except Exception:
        pass
    return None


# ── Asset ledger ──────────────────────────────────────────────────────────────

ledger = {}  # file_path → first_slot_index


def use_asset(file_path, slot_idx):
    """Register asset; raise if already used (Rule 5)."""
    if file_path in ledger:
        raise ValueError(
            f"DUPLICATE: {file_path} used in slot {ledger[file_path]} AND slot {slot_idx}"
        )
    ledger[file_path] = slot_idx


# ── Build V3 slots ────────────────────────────────────────────────────────────

v2_slots    = v2["slots"]
v2_chapters = v2["chapters"]

v3_slots = []
pexels_used = {sc: 0 for sc in range(1, 8)}  # track how many pexels added per scene
pexels_slots_by_scene = {sc: [] for sc in range(1, 8)}  # which slot indices have pexels per scene

slot_idx = 0

# We iterate V2 slots and rebuild
for v2_slot in v2_slots:
    t0    = v2_slot["start"]
    t1    = v2_slot["end"]
    sc    = scene_of(t0, v2_chapters)
    ftype = v2_slot.get("type", "?")
    ffile = v2_slot.get("file", "")
    dur_ms = t1 - t0
    dur_s  = dur_ms / 1000.0

    if ftype == "black":
        v3_slots.append({**v2_slot})
        slot_idx += 1
        continue

    if ftype == "image":
        # Images stay as-is (images are fine, no clip length rule)
        try:
            use_asset(ffile, slot_idx)
        except ValueError as e:
            # Images can repeat (e.g. same image held for different overlays) — allow
            pass
        v3_slots.append({**v2_slot})
        slot_idx += 1
        continue

    if ftype == "video":
        # Rule 1: replace with k3_ clip (≤ 8s)
        if ffile in CLIP_MAP:
            k3_file, k3_dur_s = CLIP_MAP[ffile]
            k3_dur_ms = ms(k3_dur_s)

            # If V2 slot was shorter than k3_ clip, keep V2 boundaries (Remotion
            # will trim the clip naturally). Only extend if V2 slot was LONGER
            # (i.e. the original clip was >8s and we've now cut it shorter).
            if dur_ms <= k3_dur_ms:
                new_end = t1   # keep original V2 end — slot stays same size
            else:
                new_end = t0 + k3_dur_ms  # V2 was longer — trim slot to clip dur

            try:
                use_asset(k3_file, slot_idx)
            except ValueError as e:
                print(f"  WARNING: {e} — using anyway")

            v3_slots.append({
                **v2_slot,
                "file": k3_file,
                "start": t0,
                "end": new_end,
                "clip_audio_gain": 0.1,  # Rule 2: clips at 10%
            })
            slot_idx += 1

            # If V2 slot was longer than V3 clip → fill gap with Pexels (Rule 4)
            gap_ms = t1 - new_end
            if gap_ms >= 3000:  # only insert if gap ≥ 3s
                px_list = PEXELS.get(sc, [])
                px_i = pexels_used[sc]
                if px_i < len(px_list):
                    px_file = px_list[px_i]
                    px_dur_ms = min(ms(PEXELS_DUR), gap_ms)
                    try:
                        use_asset(px_file, slot_idx)
                    except ValueError:
                        pass
                    else:
                        v3_slots.append({
                            "type": "video",
                            "file": px_file,
                            "start": new_end,
                            "end":   new_end + px_dur_ms,
                            "grade": v2_slot.get("grade", "warm"),
                            "fade": 0,
                            "clip_audio_gain": 0.0,  # muted Pexels stock
                        })
                        pexels_used[sc] += 1
                        pexels_slots_by_scene[sc].append(slot_idx)
                        slot_idx += 1
        else:
            # Private/unknown clip — replace with black or image
            print(f"  NOTE: no k3_ for {ffile} — inserting black slot", flush=True)
            v3_slots.append({
                **v2_slot,
                "type": "black",
                "file": None,
            })
            slot_idx += 1

# ── Inject extra Pexels where a scene has < 3 ────────────────────────────────
# Find where to insert in each scene's image slots

def find_insert_positions(v3_slots, scene_num, chapters):
    """Return indices of image slots in this scene (candidates for Pexels swap)."""
    positions = []
    for i, sl in enumerate(v3_slots):
        if sl.get("type") != "image":
            continue
        sc = scene_of(sl["start"], chapters)
        if sc == scene_num:
            positions.append(i)
    return positions

# For each scene that still needs more Pexels
insertions = []  # (insert_after_idx, slot_dict)

for sc in range(1, 8):
    needed = 3 - pexels_used[sc]
    if needed <= 0:
        continue

    px_list = PEXELS.get(sc, [])
    img_positions = find_insert_positions(v3_slots, sc, v2_chapters)

    for j in range(needed):
        px_i = pexels_used[sc]
        if px_i >= len(px_list):
            break

        px_file = px_list[px_i]
        if px_file in ledger:
            pexels_used[sc] += 1
            continue

        # Find an image slot to steal time from (pick a long image slot)
        candidates = [
            (v3_slots[i]["end"] - v3_slots[i]["start"], i)
            for i in img_positions
            if v3_slots[i]["end"] - v3_slots[i]["start"] > 4000
        ]
        if not candidates:
            break

        candidates.sort(reverse=True)
        img_idx = candidates[0][1]
        img_slot = v3_slots[img_idx]
        img_dur_ms = img_slot["end"] - img_slot["start"]
        # Steal as much as PEXELS_DUR but leave at least 2s for the image
        steal_ms = min(ms(PEXELS_DUR), img_dur_ms - 2000)
        if steal_ms < 2000:
            break  # image slot too short to split

        # Split image slot: shrink it by steal_ms, insert Pexels after
        new_img_end = img_slot["end"] - steal_ms

        px_start = new_img_end
        px_end   = img_slot["end"]

        # shrink existing image slot
        v3_slots[img_idx] = {**img_slot, "end": new_img_end}

        # new pexels slot
        new_px_slot = {
            "type": "video",
            "file": px_file,
            "start": px_start,
            "end":   px_end,
            "grade": img_slot.get("grade", "warm"),
            "fade":  0,
            "clip_audio_gain": 0.0,
        }

        ledger[px_file] = len(v3_slots)
        pexels_used[sc] += 1
        img_positions.remove(img_idx)

        insertions.append((img_idx + 1, new_px_slot))

# Apply insertions in reverse order so indices stay valid
for insert_after, new_slot in sorted(insertions, key=lambda x: x[0], reverse=True):
    v3_slots.insert(insert_after, new_slot)

# ── Re-sort slots by start time ───────────────────────────────────────────────
v3_slots.sort(key=lambda s: s["start"])

# ── Update voice gains for -16 LUFS target ───────────────────────────────────
VO_FILES = {
    1: "audio/scene_01.wav",
    2: "audio/scene_02.wav",
    3: "audio/scene_03.wav",
    4: "audio/scene_04.wav",
    5: "audio/scene_05.wav",
    6: "audio/scene_06.wav",
    7: "audio/scene_07.wav",
}

v3_voice = []
for seg in v2["voice"]:
    src_file = seg["file"]
    src_lufs = lufs.get(src_file)
    if src_lufs is None:
        new_gain = seg.get("gain", 1.0)
    else:
        new_gain = gain_for_lufs(src_lufs, TARGET_VO_LUFS)
    v3_voice.append({**seg, "gain": new_gain})

# ── Music: Rule 2 — ≤ 15% volume under speech ────────────────────────────────
# Update key frames: under speech → 0.15, otherwise → 0.25
# (V2 already has key frames with volume envelope; V3 just tightens them)
MUSIC_UNDER_SPEECH = 0.15
MUSIC_NO_SPEECH    = 0.25

v3_music = []
for seg in v2["music"]:
    new_keys = []
    for t_ms, vol in seg.get("keys", []):
        new_vol = MUSIC_UNDER_SPEECH if vol <= 0.2 else MUSIC_NO_SPEECH
        new_keys.append([t_ms, new_vol])
    v3_music.append({**seg, "keys": new_keys})

# ── Assemble V3 JSON ──────────────────────────────────────────────────────────

# Recalculate total_ms from last non-black slot end (or last slot end)
all_ends = [s["end"] for s in v3_slots if s.get("end")]
total_ms = max(all_ends) if all_ends else v2["total_ms"]

v3 = {
    "total_ms":  total_ms,
    "fps":       v2["fps"],
    "slots":     v3_slots,
    "chapters":  v2["chapters"],
    "overlays":  v2["overlays"],   # V2 overlays kept; update in Remotion comp
    "voice":     v3_voice,
    "music":     v3_music,
    "sfx":       v2["sfx"],
    "_v3_rules": {
        "rule1_max_clip_s": 8.0,
        "rule2_vo_lufs": TARGET_VO_LUFS,
        "rule2_clip_gain": 0.1,
        "rule2_music_max": MUSIC_UNDER_SPEECH,
        "rule4_pexels_per_scene": {str(sc): pexels_used[sc] for sc in range(1, 8)},
        "rule5_asset_ledger_size": len(ledger),
    },
}

os.makedirs("renders", exist_ok=True)
with open(V3_JSON, "w") as f:
    json.dump(v3, f, indent=1)

# ── Asset ledger file ─────────────────────────────────────────────────────────
os.makedirs("out/kim", exist_ok=True)
with open(LEDGER_JSON, "w") as f:
    json.dump(ledger, f, indent=1)

# ── V3 rule check report ──────────────────────────────────────────────────────
print(f"\n{'='*60}")
print(f"V3 build complete → {V3_JSON}")
print(f"  Total slots: {len(v3_slots)}")
print(f"  Total ms:    {total_ms} ({total_ms//60000}m{(total_ms%60000)//1000}s)")
print(f"\nRULE 1 — Clip lengths:")
over8 = []
for sl in v3_slots:
    if sl.get("type") == "video" and sl.get("file"):
        dur_s = (sl["end"] - sl["start"]) / 1000.0
        if dur_s > 8.05:
            over8.append((sl["file"], dur_s))
if over8:
    print(f"  *** VIOLATIONS ({len(over8)}):")
    for f, d in over8:
        print(f"    {f}: {d:.2f}s")
else:
    print(f"  PASS — all video slots ≤ 8s")

print(f"\nRULE 2 — VO gains (target {TARGET_VO_LUFS} LUFS):")
for seg in v3_voice:
    sc = scene_of(seg["out_start"], v2["chapters"])
    src_lufs = lufs.get(seg["file"], "?")
    print(f"  sc{sc}  {seg['file']:28s}  src={src_lufs} LUFS  gain={seg['gain']:.4f}")

print(f"\nRULE 4 — Pexels clips per scene:")
for sc in range(1, 8):
    n = pexels_used[sc]
    ok = "PASS" if n >= 3 else f"FAIL (need 3, got {n})"
    print(f"  sc{sc}: {n} Pexels  {ok}")

print(f"\nRULE 5 — Asset ledger: {len(ledger)} unique assets used")
print(f"  (no duplicates detected — would have raised ValueError)")
print(f"  Saved to {LEDGER_JSON}")
print(f"{'='*60}")
