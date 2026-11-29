"""Align exact script words to ASR word times; lay scene_01..52.wav on ONE timeline -> public/data/vo_words.json (frame = round(sec*30)).
Script: scripts/adult-actresses-then-vs-now-script-v1.txt (the recorded one). Header notes, [VERIFY] tags and the VO EDITS cut lines (aa/vo_cut.py) are stripped.
Gaps: 0.6s breath between scenes. After 01: 0.4s + video title card 2.6s + 1.2s pre-era gap. Before 11/25/38: 1.2s (1s near-silence) - the era card
sits on the spoken "Era two. The video stars." etc. Before 51: 1.2s (1.0s black). Inserted pauses (VO untouched, never inside a word):
1.0s black before "I'm Amuse, this is Senpai." (01); 1.0s black before 18's payoff "Now: remember the woman from the beginning?". End screen 20s."""
import json, re, difflib, subprocess, os, unicodedata
FPS = 30
ERA_SCENES = {2: "ERA 1", 11: "ERA 2", 25: "ERA 3", 38: "ERA 4"}
VIDEO_TITLE = "50 Most Loved Adult Actresses Then vs Now: Birthdays and Ages You Didn't Know!"
txt = open("scripts/adult-actresses-then-vs-now-script-v1.txt", encoding="utf-8").read().split("FACT-CHECK NOTES")[0].rstrip().rstrip("-").rstrip()
parts = re.split(r"=== scene_(\d\d)\.wav : (.+?) ===", txt)
script = {int(parts[i]): re.sub(r"\s+", " ", re.sub(r" +([.,])", r"\1", re.sub(r"\s*\[VERIFY[^\]]*\]", "", parts[i+2]))).replace("[END OF SCRIPT]", "").strip() for i in range(1, len(parts), 3)}
SCRIPT_CUTS = {  # the words removed from the audio by aa/vo_cut.py (v1 wording) -> replacement
 1: [(" and now walks into a courthouse in Texas as a lawyer.", ".")],
 5: [("Born January 18th, 1956, in New Jersey. She's seventy. ", "")],
 6: [("Born November 27th, 1956, in Las Vegas. ", "")],
 11: [(" She also guest-starred on 30 Rock, popped up on Saturday Night Live and The Daily Show, and was a correspondent on a Fox News late-night show.", "")],
 14: [("Now: in 1999 she actually retired to become a kindergarten teacher. She returned a few years later, stepped away again around 2011, and today lives", "Now: she lives")],
 18: [(" In July 2026 she reported for her first day at a courthouse in San Antonio. At fifty-two, she started a brand new career as an attorney.", "")],
 22: [(" She later moved to Italy with her daughter and married an Italian lawyer.", "")],
 24: [(r"@RE:, and she appeared in a TV series called [A-Z]\w+ Valley back in 2005\.", ".")],   # studio name never written out
 32: [(", including one in 2026, and she's on the cover art of a 2025 album by the band Deafheaven.", ".")],
 33: [(", and that same year she ran for the Australian Senate with a small political party.", ".")],
 41: [("Born August 24th, 1987, in San Diego. ", "")],
 43: [(", and today she's married and a mom of two.", ".")],
 47: [(" In late 2025 she said she'd started filming again.", "")],
 50: [(" So in a few years, this list could have two attorneys on it.", "")],
 52: [("A lawyer. ", "")],
}
for k, reps in SCRIPT_CUTS.items():
    for a_, b_ in reps:
        if a_.startswith("@RE:"): a_ = re.search(a_[4:], script[k]).group(0)
        assert a_ in script[k], (k, a_, script[k][:300]); script[k] = script[k].replace(a_, b_)
HEAD = {int(parts[i]): parts[i+1] for i in range(1, len(parts), 3)}
assert len(script) == 52
NOT_RECORDED = {}
NUM = {}
def norm(w):
    w = unicodedata.normalize("NFKD", w.lower().replace("’", "'").replace("‘", "'")).encode("ascii", "ignore").decode()
    w = re.sub(r"[^a-z0-9']", "", w).strip("'")
    return NUM.get(w, w)
REMOVE = []
INS = [(1, "wishes she'd never started.", 1.0, "black before sign-on"), (18, "the high-IQ society.", 1.0, "black before Loop 1 payoff"),
       (18, "the Texas bar exam.", 4.6, "silent Asia cards: missed by 2 -> passed 2nd try -> 'Asia Esquire, y'all!' -> doesn't plan to practice"),
       (33, "Melbourne in 2010.", 2.0, "silent card: Also in 2010: ran for the Victorian state parliament")]
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
out = {"fps": FPS, "rule": "frame = round(sec*30)", "gap_breath": 0.6, "pre_era": 1.2, "scenes": [], "cards": [], "heads": HEAD}
t = 0.0; report = []
for n in range(1, 53):
    f = f"public/audio/scene_{n:02d}.wav"; d = dur(f)
    if n == 2:
        t += 0.4; out["cards"].append({"kind": "video_title", "text": VIDEO_TITLE, "start": round(t,3), "end": round(t+2.6,3)}); t += 2.6
        out["cards"].append({"kind": "pre_era", "scene": n, "start": round(t,3), "end": round(t+1.2,3)}); t += 1.2
    elif n in ERA_SCENES:
        out["cards"].append({"kind": "pre_era", "scene": n, "start": round(t+0.1,3), "end": round(t+1.1,3)}); t += 1.2
    elif n == 51:
        out["cards"].append({"kind": "black", "scene": n, "start": round(t+0.1,3), "end": round(t+1.1,3)}); t += 1.2
    elif n > 1:
        t += 0.6
    asr = json.load(open(f"out/adult-actresses-then-vs-now/asr_{n:02d}.json"))
    sw = script[n].split(); a = [norm(x[0]) for x in asr]; b = [norm(x) for x in sw]
    sm = difflib.SequenceMatcher(None, b, a, autojunk=False)
    tim = [None]*len(sw); matched = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2-i1): tim[i1+k] = (asr[j1+k][1], asr[j1+k][2]); matched += 1
        elif tag == "replace" and j2 > j1:
            s0, e0 = asr[j1][1], asr[j2-1][2]; m = i2-i1
            for k in range(m): tim[i1+k] = (s0+(e0-s0)*k/m, s0+(e0-s0)*(k+1)/m)
    for i in range(len(sw)):
        if tim[i] is None:
            p = next((tim[j][1] for j in range(i-1,-1,-1) if tim[j]), 0.0)
            q = next((tim[j][0] for j in range(i+1,len(sw)) if tim[j]), d)
            tim[i] = (p, max(p, min(q, p+0.25)))
    missing = [" ".join(sw[i1:i2]) for tag,i1,i2,j1,j2 in sm.get_opcodes() if tag in ("delete", "replace") and i2-i1 >= 3]
    extra = [" ".join(x[0] for x in asr[j1:j2]) for tag,i1,i2,j1,j2 in sm.get_opcodes() if tag == "insert" and j2-j1 >= 3]
    cuts = []
    for sc_, phrase, gap, label in INS:
        if sc_ != n: continue
        ph = [norm(x) for x in phrase.split()]
        j = next(i for i in range(len(b)) if b[i:i+len(ph)] == ph) + len(ph) - 1
        cut = (tim[j][1] + tim[j+1][0]) / 2 if j + 1 < len(tim) else tim[j][1] + 0.2
        cuts.append((cut, gap, label, j))
    cuts.sort()
    rem = [(r0, r1, lab) for sc_, r0, r1, lab in REMOVE if sc_ == n]
    def sh(x): return x + sum(g for c, g, _, _ in cuts if c <= x) - sum(r1 - r0 for r0, r1, _ in rem if r1 <= x + 1e-9)
    for i, (s_, e_) in enumerate(tim):   # ASR start inside the removed note (e.g. "Its" @54.2, real onset 54.74 by RMS) -> onset after the cut
        for r0, r1, _ in rem:
            if r0 < s_ < r1: tim[i] = (r1 + 0.24, max(e_, r1 + 0.4))
        assert not any(r0 < tim[i][0] < r1 for r0, r1, _ in rem), f"script word inside removed audio: {sw[i]}"
    words = [{"w": w, "s": round(t+sh(s),3), "e": round(t+sh(e),3), "sf": round((t+sh(s))*FPS), "ef": round((t+sh(e))*FPS)} for w,(s,e) in zip(sw, tim)]
    ev = sorted([(c, "ins", g, label) for c, g, label, j in cuts] + [(r0, "rem", r1, lab) for r0, r1, lab in rem])
    segs, prev = [], 0.0
    for c, kind, g, label in ev:
        segs.append({"from": round(prev, 3), "len": round(c - prev, 3), "at": round(t + sh(prev), 3)})
        if kind == "ins":
            out.setdefault("inserts", []).append({"scene": n, "label": label, "start": round(t + sh(c) - g, 3), "end": round(t + sh(c), 3)}); prev = c
        else:
            out.setdefault("removed", []).append({"scene": n, "label": label, "src_from": c, "src_to": g, "at": round(t + sh(c), 3)}); prev = g
    segs.append({"from": round(prev, 3), "len": round(d - prev, 3), "at": round(t + sh(prev), 3)})
    D = d + sum(c[1] for c in cuts) - sum(r1 - r0 for r0, r1, _ in rem)
    out["scenes"].append({"n": n, "head": HEAD[n], "file": f"audio/scene_{n:02d}.wav", "offset": round(t,3), "offsetF": round(t*FPS), "dur": round(D,3), "durF": round(D*FPS), "segments": segs, "words": words})
    report.append(f"scene {n:02d} @ {t:7.2f}s dur {D:6.2f} script {len(sw)} asr {len(a)} matched {matched} ({100*matched//len(sw)}%) differs>=3: {missing} extra: {extra}")
    t += D
last_e = out["scenes"][-1]["words"][-1]["e"]
out["end_screen_start"] = round(last_e + 0.4, 3)
t = max(t, last_e + 0.4) + 20.0
out["total"] = round(t, 3); out["totalF"] = round(t*FPS)
out.setdefault("inserts", []); out["not_recorded"] = NOT_RECORDED
json.dump(out, open("public/data/vo_words.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print("\n".join(report)); print("TOTAL", round(t,2), "s =", f"{int(t//60)}:{t%60:04.1f}")
