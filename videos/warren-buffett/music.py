"""Music plan (scripts/music.md) -> out/warren-buffett/music.json + music_plan.md.
Files public/audio/n/*.mp3 levelled to -16 LUFS; gain = pct/100*2.0 (13% -> about 12 dB under the -16 LUFS VO).
Beds 12-15%; 8% under every 🔊 bite; 1 s dip on "Wait. How does that work?"; chapter cards: 1 s near-silence then a 30-35% swell.
Long Road Ahead and Hidden Agenda are shorter than their sections: a second pass re-enters on a downbeat (librosa beat grid), 1.2 s crossfade."""
import json, math, re, unicodedata, subprocess, librosa, numpy as np
TL = json.load(open("public/data/timeline.json", encoding="utf-8"))
SC = {s["scene"]: s for s in TL["scenes"]}; T = TL["total"]
W = {}
for w in TL["words"]: W.setdefault(w["scene"], []).append(w)
def norm(w): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())
def at(sc, phrase):
    t = [norm(w["w"]) for w in W[sc]]; p = [norm(x) for x in phrase.split()]
    h = [i for i in range(len(t)) if t[i:i+len(p)] == p]
    if len(h) != 1: raise SystemExit(f"phrase {sc} {phrase}: {h}")
    return W[sc][h[0]]["s"], W[sc][h[0] + len(p) - 1]["e"]
card = {(c["kind"], c["scene"]): c for c in TL["cards"]}; bites = TL["inserts"]
F = {1: "01_investigations", 2: "02_cleansoul", 3: "03_deliberatethought", 4: "04_longroadahead", 5: "05_carefree", 6: "06_hiddenagenda", 7: "07_wistfulharp", 8: "08_lightlessdawn", 9: "09_heartbreaking"}
TITLE = {1: "Investigations", 2: "Clean Soul", 3: "Deliberate Thought", 4: "Long Road Ahead", 5: "Carefree", 6: "Hidden Agenda", 7: "Wistful Harp", 8: "Lightless Dawn", 9: "Heartbreaking"}
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"public/audio/n/{f}.mp3"], capture_output=True, text=True).stdout)
_beats = {}
def downbeats(n):
    if n not in _beats:
        y, sr = librosa.load(f"public/audio/n/{F[n]}.mp3", sr=22050, mono=True); _, b = librosa.beat.beat_track(y=y, sr=sr, units="time"); _beats[n] = np.array(b[::4])
    return _beats[n]
tracks = []
def track(n, a, b, keys, fin=1.0, fout=1.0, note="", offset=0.0):
    src = sorted(keys)
    def v(x):   # linear value of the planned curve at x (so a clamped window keeps the right level at its edges)
        if x <= src[0][0]: return src[0][1]
        for (t0, p0), (t1, p1) in zip(src, src[1:]):
            if t0 <= x <= t1: return p0 if t1 - t0 < 1e-6 else p0 + (p1 - p0) * (x - t0) / (t1 - t0)
        return src[-1][1]
    ks = [[round(a, 3), round(v(a), 2)]] + [[round(t, 3), p] for t, p in src if a < t < b] + [[round(b, 3), round(v(b), 2)]]
    for bt in bites:
        if a < bt["start"] < b:
            before = ([p for t, p in ks if t <= bt["start"]] or [ks[0][1]])[-1]
            ks = [k for k in ks if not (bt["start"] - 0.35 <= k[0] <= bt["audio_end"] + 0.4)]
            ks += [[round(bt["start"] - 0.35, 3), before], [round(bt["start"] - 0.05, 3), 8], [round(bt["audio_end"], 3), 8], [round(bt["audio_end"] + 0.4, 3), before]]
    L = dur(F[n])
    tracks.append(dict(file=f"audio/n/{F[n]}.mp3", n=n, title=TITLE[n], offset=round(offset, 3), start=round(a, 3), end=round(b, 3), keys=sorted(ks), fadeIn=fin, fadeOut=fout,
                       note=note, track_len=round(L, 1), loops=(b - a) + offset > L + 0.05))
def long_bed(n, a, b, keys, note):
    """play a..b; if the track is too short, cut once on a downbeat and re-enter earlier in the track on a downbeat (1.2 s crossfade)."""
    L = dur(F[n])
    if b - a <= L - 0.5: track(n, a, b, keys, 0.3, 1.0, note); return
    db = downbeats(n); need = (b - a) - (L - 1.5)          # seconds to recover
    seam = float(db[np.argmin(abs(db - (L - 25)))])        # leave the first pass late, before the ending
    reentry = float(db[np.argmin(abs(db - (seam - need - 1.2)))])
    track(n, a, a + seam + 0.6, keys, 0.3, 1.2, note + f"; pass 1 to {seam:.1f}s (downbeat)")
    track(n, a + seam - 0.6, b, keys, 1.2, 1.0, f"pass 2 re-enters at {reentry:.1f}s (downbeat), 1.2 s crossfade", offset=reentry - 0.6)
def chapter(sc): c = card[("chapter", sc)]; return c["start"], c["end"]
def swell(a, c1, pct, peak=32): return [[a, 0], [a + 1.0, 3], [a + 1.3, peak], [c1, peak], [c1 + 0.6, pct]]
def vo0(sc): return SC[sc]["offset"]
def vo1(sc): return SC[sc]["end"]
# Hook: Investigations 13%, 1 s dip on "Wait. How does that work?"
w0, w1 = at(1, "Wait. How does that work?"); c2a, c2b = chapter(2)
track(1, 0.0, c2a + 0.6, [[0, 13], [w0 - 0.25, 13], [w0, 3], [w1 + 0.2, 3], [w1 + 0.7, 13], [c2a - 0.4, 13], [c2a + 0.6, 0]], 0.5, 0.8, "Hook 13%; 1 s dip on 'Wait. How does that work?'")
# Promise: Clean Soul (card swell) until "Who was he…", then Deliberate Thought
who0, _ = at(2, "Who was he, to make a promise that big?")
track(2, c2a, who0 + 0.6, swell(c2a, c2b, 13) + [[who0 - 0.2, 13], [who0 + 0.6, 0]], 0.3, 0.8, "card: 1 s near-silence, 32% swell; Clean Soul 13% to 'Who was he…'")
track(3, who0 - 0.6, vo1(2) + 0.9, [[who0 - 0.6, 0], [who0 + 0.2, 13], [vo1(2), 13], [vo1(2) + 0.9, 0]], 0.8, 0.9, "Deliberate Thought from 'Who was he…'")
# Plan: Long Road Ahead
c3a, c3b = chapter(3)
long_bed(4, c3a, vo1(3) + 0.9, swell(c3a, c3b, 13) + [[vo1(3), 13], [vo1(3) + 0.9, 0]], "Long Road Ahead; card swell then 13%")
# Tax: Carefree (house / breakfast) -> Hidden Agenda from "Now hold that image…"
c4a, c4b = chapter(4); h0, _ = at(4, "Now hold that image")
track(5, c4a, h0 + 0.3, swell(c4a, c4b, 14) + [[h0 - 0.5, 14], [h0 + 0.3, 0]], 0.3, 0.8, "Carefree 14% over the house and breakfast")
long_bed(6, h0 - 0.4, vo1(4) + 0.9, [[h0 - 0.4, 0], [h0 + 0.2, 13], [vo1(4), 13], [vo1(4) + 0.9, 0]], "Hidden Agenda from 'Now hold that image…'")
# Gates: Wistful Harp (card, $47B, bridge) -> 1 s black -> Lightless Dawn, very low under the Epstein lines
c5a, c5b = chapter(5); bl = card[("black", 5)]
track(7, c5a, bl["start"] + 0.3, swell(c5a, c5b, 13) + [[bl["start"] - 0.6, 13], [bl["start"] + 0.3, 0]], 0.3, 0.9, "Wistful Harp: card, $47B, bridge paragraph; out into the black")
e0, _ = at(5, "CNN reported, citing the Wall Street Journal"); e1 = next(x for x in bites if x["key"] == "gates_denial")["audio_end"] + 0.5   # low through the Gates denial bite
track(8, bl["end"] - 0.2, vo1(5) + 0.9, [[bl["end"] - 0.2, 0], [bl["end"] + 0.6, 12], [e0 - 0.6, 12], [e0, 7], [e1 + 0.3, 7], [e1 + 1.5, 12], [vo1(5), 12], [vo1(5) + 0.9, 0]],
      0.6, 0.9, "Lightless Dawn from 'Then, in July 2026…'; 7% under the Epstein lines")
# Close: Heartbreaking; 2 s swell into the final card
fh = card[("final_hold", 6)]; es = card[("endscreen", 6)]
track(9, vo0(6) - 0.8, fh["end"] + 0.6, [[vo0(6) - 0.8, 0], [vo0(6), 13], [fh["start"] - 1.6, 13], [fh["start"] + 0.4, 30], [fh["end"], 30], [fh["end"] + 0.6, 0]], 0.8, 0.6,
      "Heartbreaking 13%; 2 s swell to 30% into the final card")
track(2, es["start"] - 0.4, T, [[es["start"] - 0.4, 0], [es["start"] + 1.5, 35], [T - 8, 35], [T, 0]], 0.4, 0.1, "end screen: Clean Soul 35%, 8 s fade", offset=150.0)
lv = lambda p: round(-16 + 20 * math.log10(p / 100 * 2.0), 1)
for t in tracks:
    ks = t["keys"]; held = {}
    for (a, p), (b, q) in zip(ks, ks[1:]):
        if abs(p - q) < 0.01 and p > 0.5: held[p] = held.get(p, 0) + b - a
    vals = [p for _, p in ks if p > 0.5]
    t["bed_lufs"] = lv(max(held, key=held.get)) if held else None; t["peak_lufs"] = lv(max(vals)) if vals else None
json.dump(dict(gain_rule="gain = pct/100*2.0 on -16 LUFS files", tracks=tracks), open("out/warren-buffett/music.json", "w", encoding="utf-8"), indent=1)
def ts(x): return f"{int(x//60)}:{x%60:05.2f}"
L = ["| track | from | to | file offset | bed | max | loops? | notes |", "|---|---|---|---|---|---|---|---|"]
for t in tracks: L.append(f"| {t['title']} | {ts(t['start'])} | {ts(t['end'])} | {t['offset']}s | {t['bed_lufs']} LUFS | {t['peak_lufs']} LUFS | {'YES' if t['loops'] else 'no'} ({t['track_len']}s track) | {t['note']} |")
open("out/warren-buffett/music_plan.md", "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
