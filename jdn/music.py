"""Music plan (Section 1 of the brief) -> out/jaden-smith/music.json.
Files: public/audio/n/*.mp3 (each at -16 LUFS). Level: gain = pct/100 * 2.0  (12% -> -28.4 LUFS, ~12 dB under the -16 VO).
Keys are [abs_seconds, pct]. Ducks to 0 (or ~-30 dB) under every bite. Crossfades sit in speech pauses."""
import json, re, unicodedata, math
vo = json.load(open("public/data/vo_words.json", encoding="utf-8"))
SC = {s["n"]: s for s in vo["scenes"]}; T = vo["total"]
def norm(w): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())
def at(sc, phrase, nth=0):
    W = SC[sc]["words"]; t = [norm(w["w"]) for w in W]; p = [norm(x) for x in phrase.split()]
    hits = [i for i in range(len(t)) if t[i:i+len(p)] == p]
    if len(hits) <= nth: raise SystemExit(f"phrase not found: {sc} {phrase}")
    i = hits[nth]; return W[i]["s"], W[i + len(p) - 1]["e"]
def start(sc): return SC[sc]["offset"]
def end(sc): return SC[sc]["offset"] + SC[sc]["dur"]
cards = vo["cards"]
def card(kind, sc=None): return next(c for c in cards if c["kind"] == kind and c.get("scene") == sc)
bites = [x for x in vo["inserts"] if x["label"].startswith("bite:")]
F = {1: "01_opening_HiddenAgenda", 2: "02_lamy_DarkestChild", 3: "03_heir_CleanSoul", 4: "04_afterearth_DeliberateThought", 5: "05_pop_OnTheFlip",
     6: "06_cheeky_GreatPigInTheSty", 7: "07_sincere_WistfulHarp", 8: "08_paris_JazzInParis", 9: "09_answer_Investigations", 10: "11_endscreen_BlueSkies"}
ZERO = ("r7isb4Cu6Xc", "L8SDaFtfP00", "upEzjd_yYtY", "u1_EvuzJKK0")   # brief: 0 under Pursuit, Ellen, Tyler, ABC; Louboutin ~-30 dB
tracks = []
def track(n, a, b, keys, fin=1.0, fout=1.0, note=""):
    ks = sorted([[round(min(max(t, a), b), 3), p] for t, p in keys if t <= b + 0.01])
    for bt in bites:
        if a < bt["start"] < b:
            before = max([p for t, p in ks if t <= bt["start"]] or [ks[0][1]])
            d = 0.0 if any(z in bt["label"] for z in ZERO) else before * 0.03
            ks = [k for k in ks if not (bt["start"] - 0.25 <= k[0] <= bt["end"] + 0.3)]
            ks += [[round(bt["start"] - 0.25, 3), before], [round(bt["start"], 3), d], [round(bt["end"], 3), d], [round(bt["end"] + 0.3, 3), before]]
    tracks.append(dict(file=f"audio/n/{F[n]}.mp3", name=F[n], start=round(a, 3), end=round(b, 3), keys=sorted(ks), fadeIn=fin, fadeOut=fout, note=note, missing=False))

# 01 Hidden Agenda 14%; 0 for one beat on "Real? Fake? Some kind of joke?"; back on "Here's the thing."; swell 35% in the pause before "I'm Amuse"
r0, _ = at(1, "Real? Fake?"); _, j1 = at(1, "Some kind of joke?"); ht0, _ = at(1, "Here's the thing."); am0, am1 = at(1, "I'm Amuse, this is Senpai.")
vt = card("video_title"); blk = next(x for x in vo["inserts"] if x["label"].startswith("black"))
track(1, 0, vt["end"] + 0.4, [[0, 14], [r0 - 0.08, 14], [r0, 0], [j1 + 0.05, 0], [ht0 - 0.05, 14], [blk["start"] - 0.1, 14], [blk["start"] + 0.4, 35],
      [am0, 22], [am1 + 0.2, 35], [vt["end"] - 0.2, 35], [vt["end"] + 0.4, 0]], 0.5, 0.6, "0 on 'Real? Fake? joke?'; 35% swell in the 1s black + title card")
# 02 Darkest Child 10%; drops out COMPLETELY on "Yes. Married. Hold onto that." (dry), then gone for the rest of 02
c2 = card("chapter", 2); y0, _ = at(2, "Yes. Married.")
track(2, c2["start"], y0 + 0.05, [[c2["start"], 10]], 1.0, 0.04, "hard out on 'Yes. Married.'; 02 ends dry")
# 03 Clean Soul 12%; 0 under the Pursuit bite; swell 30% on "He was twelve..."; 1.5s fade on "It didn't last."
c3 = card("chapter", 3); tw0, tw1 = at(3, "He was twelve, with a hit movie and a hit song."); idl0, idl1 = at(3, "It didn't last.")
track(3, c3["start"], idl1 + 0.3, [[c3["start"], 12], [tw0 - 0.2, 12], [tw0, 30], [tw1 + 0.3, 30], [tw1 + 0.9, 12], [idl0 - 0.1, 12], [idl1 + 0.3, 0]], 0.8, 0.1,
      "swell 30% on 'He was twelve'; 1.5s fade over 'It didn't last.'")
# 04 Deliberate Thought 10%; HARD CUT after "He was fourteen.", 1s silence; back at 8% on "Most child stars break..."
c4 = card("chapter", 4); _, f1 = at(4, "He was fourteen."); mc0, _ = at(4, "Most child stars")
track(4, c4["start"], f1 + 0.05, [[c4["start"], 10]], 0.8, 0.03, "hard cut to silence after 'He was fourteen.'")
track(4, mc0 - 0.05, end(4) + 0.1, [[mc0, 8]], 0.4, 0.3, "back in at 8% on 'Most child stars'")
# 05-06 On The Flip 16% (+2 dB through the meme montage, 25% in gaps); 0 under Ellen and Tyler bites
pr0, _ = at(5, "You probably remember the tweets."); _, wr1 = at(5, "Whole websites ranked them."); oe0, _ = at(5, "On Ellen,")
ac0, _ = at(6, "At a concert,"); _, tl1 = at(6, "Tyler laughed it off."); an0, _ = at(6, "And on his next album,"); _, se1 = at(6, "Somebody else said it for him.")
xa = ac0 - 0.3; xb = (tl1 + an0) / 2
track(5, pr0 - 0.1, xa + 1.0, [[pr0, 20], [wr1 + 0.2, 20], [oe0 - 0.1, 16], [end(5) - 0.4, 25], [start(6) - 0.2, 25], [start(6) + 0.2, 16]], 0.05, 1.0,
      "switch in on the tweets; +2 dB meme montage; 25% in the 05-06 gap")
track(6, xa - 0.3, xb + 1.0, [[xa, 14]], 1.0, 2.0, "Great Pig ONLY 'At a concert...' to 'Tyler laughed it off.'")
track(5, xb - 1.0, se1 + 0.6, [[xb, 16]], 2.0, 1.2, "On The Flip back (2s crossfade in the pause); fade out on 'Somebody else said it for him.'")
# 07 Wistful Harp 11%; 6% under Red Table Talk + Oscars; 20% on "A real address." (carries the map pin into 08)
c7 = card("chapter", 7); rt0, _ = at(7, "That same year, on his mother's show"); _, dr1 = at(7, "drained."); os0, _ = at(7, "In 2022,"); _, os1 = at(7, "at the Oscars.")
ra0, ra1 = at(7, "A real address."); l1, _ = at(8, "In September 2025,")
track(7, c7["start"], l1 + 0.6, [[c7["start"], 11], [rt0 - 0.3, 11], [rt0, 6], [dr1 + 0.2, 6], [dr1 + 0.6, 11], [os0 - 0.3, 11], [os0, 6], [os1 + 0.2, 6], [os1 + 0.6, 11],
      [ra0 - 0.2, 11], [ra0, 20], [l1 - 0.2, 20], [l1 + 0.6, 0]], 0.8, 0.8, "6% under Red Table Talk + Oscars; 20% on 'A real address.' through the Paris card")
# 08 Jazz in Paris from the Louboutin announcement, 12% rising to 18%; CUT TO SILENCE on "So. Is it real?"
ir0, _ = at(8, "So. Is it real?")
track(8, l1 - 0.2, ir0, [[l1, 12], [ir0 - 0.5, 18]], 0.8, 0.03, "12% rising to 18%; hard cut to silence on 'So. Is it real?'")
# 09 Investigations 9%; 0 under ABC; 2s crossfade into Clean Soul on "So, as far as anyone can prove, it isn't real."
hk0, _ = at(9, "Here's what we actually know."); sf0, _ = at(9, "So, as far as anyone can prove,")
_, bl1 = at(9, "how fast the world believed it."); fa0, fa1 = at(9, "I'm Amuse, this is Senpai.")
track(9, hk0 - 0.05, sf0 + 1.0, [[hk0, 9]], 0.05, 2.0, "hard in on 'Here's what we actually know.'")
track(3, sf0 - 1.0, fa1 + 2.0, [[sf0, 12], [bl1, 12], [bl1 + 0.5, 35], [fa0 - 0.2, 35], [fa0, 22], [fa1 + 0.3, 22], [fa1 + 2.0, 0]], 2.0, 1.5,
      "Clean Soul returns (callback to 03); swell 35% after 'how fast the world believed it.'")
# end screen: Blue Skies (Silent Partner; levelled copy already in the repo as audio/n/11_endscreen_BlueSkies.mp3) after "I'm Amuse, this is Senpai.", up to 35%, 8s fade out
track(10, fa1 + 0.2, T, [[fa1 + 0.2, 0], [fa1 + 2.2, 35], [T - 8, 35], [T, 0]], 0.5, 0.2, "end screen: Blue Skies crossfades in, 35%, 8s fade out")
for t in tracks:
    vals = [p for _, p in t["keys"] if p > 0.5]; lv = lambda p: round(-16 + 20 * math.log10(p / 100 * 2.0), 1)
    t["bed_lufs"] = lv(sorted(vals)[len(vals)//2]) if vals else None; t["peak_lufs"] = lv(max(vals)) if vals else None
json.dump(dict(gain_rule="gain = pct/100*2.0 on -16 LUFS files", tracks=tracks), open("out/jaden-smith/music.json", "w"), indent=1)
for t in tracks: print(f"{t['name']:34} {t['start']:7.2f}-{t['end']:7.2f}  bed {t['bed_lufs']}  max {t['peak_lufs']}  {t['note']}")
