"""Align exact script words to ASR word times; lay scene_01..09.wav on one timeline -> public/data/vo_words.json.
Script: scripts/jaden-smith-script-v2.txt. Header above scene_01 and every [VERIFY: ...] tag are stripped (never narration).
Gaps: after 01: 0.5s, video title card 2.6s, 0.6s, chapter 02 (1.8s), 0.6s. Before 03-08: 1.2s (04/05: 1.0s black inside it) + chapter 1.8s + 0.6s.
Before 09: 1.2s (1.0s black, NO title card, hard cut in on "Here's what we actually know."). End screen 20s.
Inserted pauses (never cut words, VO itself untouched): out/jaden-smith/inserts.json [scene, phrase before pause, seconds, label]."""
import json, re, difflib, subprocess, os, unicodedata
FPS = 30
TITLES = {2: "Who Is Michèle Lamy?", 3: "The Heir", 4: "After Earth", 5: "The Internet's Favorite Weirdo", 6: "The Time He Fooled Everyone", 7: "The Side Nobody Memes", 8: "Paris"}
BLACK = {4, 5, 9}
VIDEO_TITLE = "Jaden Smith & Michèle Lamy \"Engaged\"? The Truth About Will Smith's Son"
txt = open("scripts/jaden-smith-script-v2.txt", encoding="utf-8").read()
txt = re.sub(r"\s*\[VERIFY:[^\]]*\]", "", txt)
parts = re.split(r"=== scene_(\d\d)\.wav : (.+?) ===", txt)
script = {int(parts[i]): parts[i+2].strip() for i in range(1, len(parts), 3)}
# Script lines the narrator did not record (checked by ear/RMS: 1.4s gap between "2006." and "Yes."). Never shown as narration.
NOT_RECORDED = {2: "Today their company sits behind one of the darkest, most influential labels in fashion. Lamy is famous for gold teeth, tattooed fingers, and boxing gyms she turns into art."}
for k, v in NOT_RECORDED.items():
    assert v in script[k]; script[k] = script[k].replace(v, " ").replace("  ", " ")
NUM = {"28": "twentyeight", "82": "eightytwo", "8th": "eighth", "80": "eightypercent"}
def norm(w):
    w = unicodedata.normalize("NFKD", w.lower().replace("’", "'").replace("‘", "'")).encode("ascii", "ignore").decode()
    w = re.sub(r"[^a-z0-9']", "", w).strip("'")
    return NUM.get(w, w)
# Spoken non-script audio removed (scene, from, to in scene-local seconds): the narrator read the [VERIFY] note aloud in scene_03.
REMOVE = [(3, 51.40, 54.50, "spoken [VERIFY: 2010 worldwide box office] note")]
INS = json.load(open("out/jaden-smith/inserts.json")) if os.path.exists("out/jaden-smith/inserts.json") else []
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
out = {"fps": FPS, "rule": "frame = round(sec*30)", "gap_breath": 0.6, "pre_title": 1.2, "title_dur": 1.8, "scenes": [], "cards": []}
t = 0.0; report = []
for n in range(1, 10):
    f = f"public/audio/scene_{n:02d}.wav"; d = dur(f)
    if n == 2:
        t += 0.5; out["cards"].append({"kind": "video_title", "text": VIDEO_TITLE, "start": round(t,3), "end": round(t+2.6,3)}); t += 2.6
        t += 0.6; out["cards"].append({"kind": "chapter", "scene": 2, "text": TITLES[2], "start": round(t,3), "end": round(t+1.8,3)}); t += 1.8 + 0.6
    elif n in TITLES:
        if n in BLACK: out["cards"].append({"kind": "black", "scene": n, "start": round(t+0.1,3), "end": round(t+1.1,3)})
        t += 1.2; out["cards"].append({"kind": "chapter", "scene": n, "text": TITLES[n], "start": round(t,3), "end": round(t+1.8,3)}); t += 1.8 + 0.6
    elif n == 9:
        out["cards"].append({"kind": "black", "scene": n, "start": round(t+0.1,3), "end": round(t+1.1,3)}); t += 1.2
    asr = json.load(open(f"out/jaden-smith/asr_{n:02d}.json"))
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
    out["scenes"].append({"n": n, "file": f"audio/scene_{n:02d}.wav", "offset": round(t,3), "offsetF": round(t*FPS), "dur": round(D,3), "durF": round(D*FPS), "segments": segs, "words": words})
    report.append(f"scene {n:02d} @ {t:7.2f}s dur {D:6.2f} script {len(sw)} asr {len(a)} matched {matched} ({100*matched//len(sw)}%) differs>=3: {missing} extra: {extra}")
    t += D
last_e = out["scenes"][-1]["words"][-1]["e"]
out["end_screen_start"] = round(last_e + 0.4, 3)
t = max(t, last_e + 0.4) + 20.0
out["total"] = round(t, 3); out["totalF"] = round(t*FPS)
out.setdefault("inserts", []); out["not_recorded"] = NOT_RECORDED
json.dump(out, open("public/data/vo_words.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print("\n".join(report)); print("TOTAL", round(t,2), "s =", f"{int(t//60)}:{t%60:04.1f}")
