"""Music plan (Section 1 of the brief) -> out/jennifer-lawrence/music.json.
Files: public/audio/n/*.mp3 (each normalised to -16 LUFS). Level: gain = pct/100 * 2.0, so 12% -> -28.4 LUFS, 10% -> -30 LUFS (bed 20-25 dB under the -16 VO).
Keys are [abs_seconds, pct]. Ducks under every bite to ~-30 dB (pct * 0.03), Ariana: 0. Crossfades sit in speech pauses."""
import json, re, unicodedata, math
vo = json.load(open("public/data/vo_words.json")); slots = json.load(open("out/jennifer-lawrence/slot_map.json"))["slots"]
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
def card(kind, sc): return next(c for c in cards if c["kind"] == kind and c.get("scene") == sc)
bites = [x for x in vo["inserts"] if x["label"].startswith("bite:")]
F = {1: "01_opening_Investigations", 2: "02_thinking_DeliberateThought", 3: "03_emotional_CleanSoul", 4: "04_uneasy_HiddenAgenda", 5: "05_pop_OnTheFlip",
     6: "06_cheeky_GreatPigInTheSty", 7: "07_dark_DarkestChild", 8: "08_megryan_Gymnopedie", 9: "09_jltimeline_Ether", 10: "10_verdict_WistfulHarp", 11: "11_endscreen_BlueSkies"}
tracks = []
def track(n, a, b, keys, fin=1.0, fout=1.0, note=""):
    ks = sorted([[round(min(max(t, a), b), 3), p] for t, p in keys if t <= b + 0.01])
    for bt in bites:   # duck to ~-30 dB under every bite (Ariana: 0)
        if a < bt["start"] < b:
            lvl = 0.0 if "YIisWMF7T7Y" in bt["label"] else None
            before = max([p for t, p in ks if t <= bt["start"]] or [ks[0][1]])
            d = before * 0.03 if lvl is None else 0.0
            ks += [[round(bt["start"] - 0.25, 3), before], [round(bt["start"], 3), d], [round(bt["end"], 3), d], [round(bt["end"] + 0.3, 3), before]]
    tracks.append(dict(file=f"audio/n/{F[n]}.mp3", name=F[n], start=round(a, 3), end=round(b, 3), keys=sorted(ks), fadeIn=fin, fadeOut=fout, note=note))
# ---- 01 Investigations 12%; 0 for one beat on "Here's what makes this strange."; swell 35% after "...internet picked."
hs0, hs1 = at(1, "Here's what makes this strange."); _, ip1 = at(1, "the internet picked."); vt = card("video_title", None) if False else next(c for c in cards if c["kind"] == "video_title")
nl0, _ = at(1, "Jennifer Lawrence might be")
track(1, 0, vt["end"] + 0.4, [[0, 12], [hs0 - 0.1, 12], [hs0, 0], [hs1 + 0.05, 0], [nl0 - 0.05, 12], [ip1 + 0.05, 12], [ip1 + 0.6, 35], [vt["end"] - 0.2, 35], [vt["end"] + 0.4, 0]], 0.8, 0.6, "swell 35% over the 1s black + title card")
# ---- 02 Deliberate Thought 10%; 0 on "Two Dutch women."; swell 25% on "a clue, not a confession."
c2 = card("chapter", 2); dw0, dw1 = at(2, "Two Dutch women."); cl0, cl1 = at(2, "a clue, not a confession.")
track(2, c2["start"], end(2) + 0.6, [[c2["start"], 10], [dw0 - 0.1, 10], [dw0, 0], [dw1 + 0.05, 0], [dw1 + 0.35, 10], [cl0 - 0.2, 10], [cl0, 25], [cl1 + 0.6, 25], [cl1 + 1.2, 10]], 1.5, 0.6)
# ---- 03 Clean Soul 10%, swell 30% after "came out anonymous."  (FILE 1: 1s silence before the card, hard start on the card)
ca0, ca1 = at(3, "came out anonymous.")
track(3, start(3) - 0.1, end(3) + 0.3, [[start(3), 10], [ca1 + 0.05, 10], [ca1 + 0.3, 30], [ca1 + 0.9, 30], [ca1 + 1.4, 10]], 0.05, 0.6, "hard start on FILE 1")
# ---- 04 Hidden Agenda 11%, dip 6% under "came close to dying."
cd0, cd1 = at(4, "came close to dying.")
track(4, end(3) + 0.1, end(4) + 0.3, [[end(3), 11], [cd0 - 0.3, 11], [cd0, 6], [cd1 + 0.3, 6], [cd1 + 0.8, 11]], 0.5, 0.5)
# ---- 05-07 On The Flip 13%, with Great Pig ONLY under the 06 jokes; back to On The Flip before "A year later..."
fm0, _ = at(6, "For more than a decade"); _, il1 = at(6, "The internet loved it."); ay0, _ = at(6, "A year later,")
xf_out = il1 + 0.1; xf_back = min(ay0 - 0.3, il1 + 1.2)
track(5, end(4) + 0.1, fm0 + 0.3, [[end(4), 13]], 0.5, 0.6, "On The Flip (05)")
track(6, fm0 - 0.4, xf_back + 0.4, [[fm0 - 0.4, 12]], 0.6, 0.5, "Great Pig: ONLY under the 'face transplant' jokes")
track(5, xf_back - 0.4, end(7) + 0.3, [[xf_back - 0.4, 13]], 0.6, 0.5, "On The Flip returns BEFORE 'A year later, she admitted the jokes had hurt'")
# ---- 08 Clean Soul (return) 10%  (FILE 2 hard change)
track(3, start(8) - 0.1, end(8) + 0.3, [[start(8), 10]], 0.05, 0.6, "hard start on FILE 2")
# ---- 09 On The Flip (return) 10%; 0 under Ariana; hard switch to Darkest Child on "So what happens when a change can't be?"
sw0, sw1 = at(9, "So what happens when a change can't be?")
track(5, end(8) + 0.1, sw0, [[end(8), 10]], 0.5, 0.03, "hard cut out on 'So what happens...'")
# ---- 10 Darkest Child 9% held low; 2s silence after "brutally disfigured."; then 8%
_, bd1 = at(10, "brutally disfigured.")
track(7, sw0, end(10) + 0.3, [[sw0, 9], [bd1 + 0.02, 9], [bd1 + 0.1, 0], [bd1 + 2.1, 0], [bd1 + 2.4, 8]], 0.05, 0.5, "hard switch; no swells")
# ---- 11-12 Investigations (return) 12%; CUT TO SILENCE on "Same host. Same certainty. Different star." and dry to the end of 12
sh0, _ = at(12, "Same host.")
track(1, start(11) - 0.1, sh0, [[start(11), 12]], 0.05, 0.03, "hard start on FILE 3; cut to silence on 'Same host.'")
# ---- 13 Great Pig (return) 11%; dip 5% under "He said he'd almost died."
ad0, ad1 = at(13, "He said he'd almost died.")
track(6, start(13) - 0.05, end(13) + 0.3, [[start(13), 11], [ad0 - 0.2, 11], [ad0, 5], [ad1 + 0.2, 5], [ad1 + 0.7, 11]], 0.05, 0.5, "hard cut after the silence")
# ---- 14 Deliberate Thought (return) 10%
track(2, end(13) + 0.1, end(14) + 0.3, [[end(13), 10]], 0.5, 0.6)
# ---- 15 Gymnopedie 11%, swell 25% on "Aging is not that terrifying."
at0, at1 = at(15, "Aging is not that terrifying.")
track(8, start(15) - 0.1, end(15) + 0.3, [[start(15), 11], [at0 - 0.2, 11], [at0, 25], [at1 + 0.6, 25], [at1 + 1.2, 11]], 0.05, 0.6, "hard start on FILE 4")
# ---- 16 Ether 10%, 6% under every surgeon quote; swell 22% on "There it is. 'Not yet.'"
c16 = card("chapter", 16); ti0, ti1 = at(16, "There it is."); _, ny1 = at(16, "There it is. \"Not yet.\"")
q1a, _ = at(16, "Talking to Page Six,"); _, q1b = at(16, "and a brow lift."); q2a, _ = at(16, "Another said"); _, q2b = at(16, "look \"done\" to him.")
track(9, c16["start"], end(16) + 0.3, [[c16["start"], 10], [ti0 - 0.2, 10], [ti0, 22], [ny1 + 0.6, 22], [ny1 + 1.2, 10],
      [q1a - 0.3, 10], [q1a, 6], [q1b + 0.2, 6], [q2a - 0.1, 6], [q2b + 0.2, 6], [q2b + 0.7, 10]], 1.0, 0.8)
# ---- 17-18 Wistful Harp 11%; +3 dB on "Which is why the backlash is always bigger than the change." then 1s silence before 19
c17 = card("chapter", 17); wb0, wb1 = at(18, "Which is why the backlash")
track(10, c17["start"], end(18) + 0.15, [[c17["start"], 11], [wb0 - 0.2, 11], [wb0, 15.5], [end(18) - 0.1, 15.5]], 1.0, 0.25, "1s silence before 19")
# ---- 19 Clean Soul (final return) 10% rising to 18% over the last minute; swell 40% after "...Jennifer Lawrence in?"
_, wf1 = at(19, "put Jennifer Lawrence in?"); am0, am1 = at(19, "I'm Amuse.")
track(3, start(19) - 0.05, am1 + 1.5, [[start(19), 10], [max(start(19), wf1 - 60), 10], [wf1, 18], [wf1 + 0.3, 40], [am0 - 0.2, 40], [am0, 20], [am1 + 1.5, 0]], 1.0, 1.0)
# ---- End screen: Blue Skies crossfades in after "I'm Amuse. This has been Senpai.", 35%, 8s fade out
_, hs = at(19, "This has been Senpai.")
track(11, hs + 0.2, T, [[hs + 0.2, 0], [hs + 2.2, 35], [T - 8, 35], [T, 0]], 0.5, 0.2, "end screen")
for t in tracks:
    # loudness of the bed (-16 LUFS file): typical / peak level
    vals = [p for _, p in t["keys"] if p > 0.5]; lv = lambda p: round(-16 + 20 * math.log10(p / 100 * 2.0), 1)
    t["bed_lufs"] = lv(sorted(vals)[len(vals)//2]) if vals else None; t["peak_lufs"] = lv(max(vals)) if vals else None
json.dump(dict(gain_rule="gain = pct/100*2.0 on -16 LUFS files", tracks=tracks), open("out/jennifer-lawrence/music.json", "w"), indent=1)
for t in tracks: print(f"{t['name']:32} {t['start']:8.2f}-{t['end']:8.2f}  bed {t['bed_lufs']} LUFS  max {t['peak_lufs']}  {t['note']}")
