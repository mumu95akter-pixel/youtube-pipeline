"""Music plan, CASE B (9 era tracks in public/audio/) -> out/adult-actresses-then-vs-now/music.json.
Files: public/audio/aa_n/*.mp3 (each at -16 LUFS). Level: gain = pct/100 * 2.0  (12% -> -28.4 LUFS bed, ~12 dB under the -16 LUFS VO).
Keys are [abs_seconds, pct]. Era cards: 1 s near-silence, then the new bed starts with a swell (38%) on the card, ducks back at "Number".
Crossfades sit in the breaths between scenes."""
import json, re, unicodedata, math
vo = json.load(open("public/data/vo_words.json", encoding="utf-8"))
SC = {s["n"]: s for s in vo["scenes"]}; T = vo["total"]
def norm(w): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())
def at(sc, phrase):
    W = SC[sc]["words"]; t = [norm(w["w"]) for w in W]; p = [norm(x) for x in phrase.split()]
    i = next((i for i in range(len(t)) if t[i:i+len(p)] == p), None)
    if i is None: raise SystemExit(f"phrase not found: {sc} {phrase}")
    return W[i]["s"], W[i + len(p) - 1]["e"]
def start(sc): return SC[sc]["offset"]
def end(sc): return SC[sc]["offset"] + SC[sc]["dur"]
def card(kind, sc=None): return next(c for c in vo["cards"] if c["kind"] == kind and c.get("scene") == sc)
def ins(sc, pre): return next(x for x in vo["inserts"] if x["scene"] == sc and x["label"].startswith(pre))
BED = 12
F = {"open": "01_open_Investigations", "e1": "02_era1_CleanSoul", "e2": "03_era2_OnTheFlip", "asia": "04_asia_DeliberateThought", "e3": "05_era3_Ether",
     "mary": "06_mary_HiddenAgenda", "e4": "07_era4_JazzInParis", "lana": "08_lana_WistfulHarp", "end": "09_endscreen_BlueSkies"}
tracks = []
def track(k, a, b, keys, fin=1.0, fout=1.0, note=""):
    ks = sorted([[round(min(max(t, a), b), 3), p] for t, p in keys if a - 0.01 <= t <= b + 0.01])
    tracks.append(dict(file=f"audio/aa_n/{F[k]}.mp3", name=F[k], start=round(a, 3), end=round(b, 3), keys=ks, fadeIn=fin, fadeOut=fout, note=note))
def era_in(sc):  # era card: 1 s near-silence (pre_era gap), swell on the spoken era line, duck back on "Number"
    pe = card("pre_era", sc); n0, _ = at(sc, "number")
    return pe["end"], [[pe["end"], 38], [n0 - 0.3, 38], [n0 + 0.4, BED]]

# 01 Investigations: bed under the cold open; 30% in the 1 s black + 35% on the title card
blk = ins(1, "black"); vt = card("video_title"); am0, am1 = at(1, "i'm amuse")
track("open", 0, vt["end"] + 0.2, [[0, BED], [blk["start"] - 0.1, BED], [blk["start"] + 0.4, 30], [am0, 22], [am1 + 0.2, 35], [vt["end"] - 0.3, 35], [vt["end"] + 0.2, 0]],
      0.6, 0.5, "cold-open bed; swell 30-35% in the black + title card")
# Era 1: Clean Soul 02-10 (05 Sharon Mitchell sincere: duck to 9%)
a, k = era_in(2); s5, e5 = start(5), end(5)
track("e1", a, end(10) + 0.25, k + [[s5 - 0.3, BED], [s5, 9], [e5, 9], [e5 + 0.3, BED], [end(10), BED], [end(10) + 0.25, 0]], 0.3, 0.25, "era 1; 9% under Sharon Mitchell (sincere)")
# Era 2: On The Flip 11-17, 19-24; 18 = Deliberate Thought
a, k = era_in(11)
track("e2", a, start(18) + 0.4, k + [[end(17), BED], [start(18) + 0.4, 0]], 0.3, 0.9, "era 2 part 1; crossfade into Asia in the breath")
pa0, pa1 = at(18, "she passed the texas bar exam"); si = ins(18, "silent")
track("asia", end(17) - 0.2, end(18) + 0.4, [[end(17), BED], [pa1 + 0.05, BED], [pa1 + 0.15, 2], [pa1 + 0.6, 2], [pa1 + 1.2, 40], [si["end"] - 0.6, 40], [end(18), BED], [end(18) + 0.4, 0]],
      0.9, 0.9, "near zero one beat after 'passed the Texas bar exam', 40% under the silent Asia cards")
track("e2", end(18) - 0.2, end(24) + 0.25, [[end(18), BED], [end(24), BED], [end(24) + 0.25, 0]], 0.9, 0.25, "era 2 part 2 (19-24)")
# Era 3: Ether 25-37 (25 kept low/neutral 9%); 26 switches to Hidden Agenda from "here's the woman who ran for governor"
a, k = era_in(25); hw0, _ = at(26, "now here's the woman")
track("e3", a, hw0 + 0.5, k + [[at(25, "number")[0] + 0.4, 9], [end(25), 9], [start(26), BED], [hw0 + 0.5, 0]], 0.3, 1.0, "era 3; 25 low and neutral (9%)")
track("mary", hw0 - 0.5, end(26) + 0.4, [[hw0 - 0.5, BED], [hw0, 16], [hw0 + 2.5, BED], [end(26), BED], [end(26) + 0.4, 0]], 1.0, 0.9, "Mary Carey: governor run")
track("e3", end(26) - 0.2, end(37) + 0.25, [[end(26), BED], [end(37), BED], [end(37) + 0.25, 0]], 0.9, 0.25, "era 3 part 2 (27-37)")
# Era 4: Jazz in Paris 38-50; 47 ducks to 8%; 49 Mia Khalifa calm (8%)
a, k = era_in(38); s47, e47, s49, e49 = start(47), end(47), start(49), end(49)
track("e4", a, end(50) + 0.4, k + [[s47 - 0.3, BED], [s47, 8], [e47, 8], [e47 + 0.3, BED], [s49 - 0.3, BED], [s49, 8], [e49, 8], [e49 + 0.3, BED], [end(50), BED], [end(50) + 0.4, 0]],
      0.3, 0.6, "era 4; 8% under 47 and 49 (sincere)")
# 51-52 Wistful Harp; 6% under "she regrets that part of her life"; End: Blue Skies, 40% after "See you in the next one.", 8 s fade
bl = card("black", 51); rg0, rg1 = at(51, "she regrets that part of her life"); sy0, sy1 = at(52, "see you in the next one")
track("lana", bl["end"] - 0.1, sy1 + 1.2, [[bl["end"], 10], [rg0 - 0.4, 10], [rg0, 6], [rg1 + 0.3, 6], [rg1 + 0.9, 10], [end(51), BED], [sy1, BED], [sy1 + 1.2, 0]],
      0.8, 1.0, "calm; 6% under the regret line")
track("end", sy1 - 0.2, T, [[sy1, 0], [sy1 + 1.2, 40], [T - 8, 40], [T, 0]], 1.0, 0.2, "end screen: 40%, 8 s fade out")
for t in tracks:
    vals = [p for _, p in t["keys"] if p > 0.5]; lv = lambda p: round(-16 + 20 * math.log10(p / 100 * 2.0), 1)
    t["bed_lufs"] = lv(sorted(vals)[len(vals)//2]) if vals else None; t["peak_lufs"] = lv(max(vals)) if vals else None
json.dump(dict(gain_rule="gain = pct/100*2.0 on -16 LUFS files", tracks=tracks), open("out/adult-actresses-then-vs-now/music.json", "w"), indent=1)
for t in tracks: print(f"{t['name']:28} {t['start']:8.2f}-{t['end']:8.2f}  bed {t['bed_lufs']}  max {t['peak_lufs']}  {t['note']}")
