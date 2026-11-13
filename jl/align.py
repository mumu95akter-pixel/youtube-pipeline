"""Align exact script words to ASR word times; lay scene_01..19.wav on one timeline -> public/data/vo_words.json.
Gaps: 0.6s breath between scenes. After 01: 0.5s, video title card 2.6s, 0.6s, chapter card 02 (1.8s), 0.6s.
Before 03/08/11/15 (FILE cards, shown OVER the first VO line): 1.2s (1.0s black + silence).
Before 16/17/18: 1.2s (16: 1.0s black) + chapter card 1.8s + 0.6s. Before 19: 1.2s (1s silence, fade from black). End screen 20s."""
import json, re, difflib, subprocess
FPS = 30
TITLES = {2: "Why Before-and-After Photos Lie", 16: "Jennifer Lawrence: The Full File", 17: "Which File Is She In?", 18: "A Few Millimetres"}
FILES = {3: "FILE 1|SAID YES", 8: "FILE 2|UNDID IT", 11: "FILE 3|WRONGLY ACCUSED", 15: "FILE 4|SAID NOTHING"}
BLACK = {3, 8, 11, 15, 16}
txt = open("scripts/jennifer-lawrence-script-v1.txt", encoding="utf-8").read()
parts = re.split(r"=== scene_(\d\d)\.wav : (.+?) ===", txt)
script = {int(parts[i]): parts[i+2].strip() for i in range(1, len(parts), 3)}
NUM = {"1": "one"}
def norm(w):
    w = w.lower().replace("’", "'").replace("‘", "'").replace("é", "e")
    w = re.sub(r"[^a-z0-9']", "", w).strip("'")
    return NUM.get(w, w)
import os
# Inserted pauses (never cuts words): [scene, "phrase whose last word precedes the pause", seconds, label]
INS = json.load(open("out/jennifer-lawrence/inserts.json")) if os.path.exists("out/jennifer-lawrence/inserts.json") else []
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
out = {"fps": FPS, "rule": "frame = round(sec*30)", "gap_breath": 0.6, "pre_title": 1.2, "title_dur": 1.8, "scenes": [], "cards": []}
t = 0.0; report = []
for n in range(1, 20):
    f = f"public/audio/scene_{n:02d}.wav"; d = dur(f)
    if n == 2:
        t += 0.5; out["cards"].append({"kind": "video_title", "text": "What Happened to Jennifer Lawrence's Face? And 19 More Stars", "start": round(t,3), "end": round(t+2.6,3)}); t += 2.6
        t += 0.6; out["cards"].append({"kind": "chapter", "scene": 2, "text": TITLES[2], "start": round(t,3), "end": round(t+1.8,3)}); t += 1.8 + 0.6
    elif n in TITLES:
        if n in BLACK: out["cards"].append({"kind": "black", "scene": n, "start": round(t+0.1,3), "end": round(t+1.1,3)})
        t += 1.2; out["cards"].append({"kind": "chapter", "scene": n, "text": TITLES[n], "start": round(t,3), "end": round(t+1.8,3)}); t += 1.8 + 0.6
    elif n in FILES or n == 19:
        if n in BLACK: out["cards"].append({"kind": "black", "scene": n, "start": round(t+0.1,3), "end": round(t+1.1,3)})
        t += 1.2
    elif n > 1: t += 0.6
    asr = json.load(open(f"out/jennifer-lawrence/asr_{n:02d}.json"))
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
    extra = [" ".join(x[0] for x in asr[j1:j2]) for tag,i1,i2,j1,j2 in sm.get_opcodes() if tag in ("insert",) and j2-j1 >= 3]
    # split points: middle of the pause after the phrase
    cuts = []
    for sc_, phrase, gap, label in INS:
        if sc_ != n: continue
        ph = [norm(x) for x in phrase.split()]
        j = next(i for i in range(len(b)) if b[i:i+len(ph)] == ph) + len(ph) - 1
        cut = (tim[j][1] + tim[j+1][0]) / 2 if j + 1 < len(tim) else tim[j][1] + 0.2
        cuts.append((cut, gap, label, j))
    cuts.sort()
    def sh(x): return x + sum(g for c, g, _, _ in cuts if c <= x)
    words = [{"w": w, "s": round(t+sh(s),3), "e": round(t+sh(e),3), "sf": round((t+sh(s))*FPS), "ef": round((t+sh(e))*FPS)} for w,(s,e) in zip(sw, tim)]
    segs, prev = [], 0.0
    for c, g, label, j in cuts:
        segs.append({"from": round(prev, 3), "len": round(c - prev, 3), "at": round(t + sh(prev), 3)})
        out.setdefault("inserts", []).append({"scene": n, "label": label, "start": round(t + sh(c) - g, 3), "end": round(t + sh(c), 3), "after_word": j})
        prev = c
    segs.append({"from": round(prev, 3), "len": round(d - prev, 3), "at": round(t + sh(prev), 3)})
    out["scenes"].append({"n": n, "file": f"audio/scene_{n:02d}.wav", "offset": round(t,3), "offsetF": round(t*FPS), "dur": round(d + sum(c[1] for c in cuts),3), "durF": round((d + sum(c[1] for c in cuts))*FPS), "segments": segs, "words": words})
    d = d + sum(c[1] for c in cuts)
    if n in FILES: out["cards"].append({"kind": "file", "scene": n, "text": FILES[n], "start": round(words[0]["s"] - 0.15, 3), "end": None})  # end = end of the FILE line, set by build_slots
    report.append(f"scene {n:02d} @ {t:7.2f}s dur {d:6.2f} script {len(sw)} asr {len(a)} matched {matched} ({100*matched//len(sw)}%) differs>=3: {missing} extra: {extra}")
    t += d
_, last_e = out["scenes"][-1]["words"][-1]["s"], out["scenes"][-1]["words"][-1]["e"]
out["end_screen_start"] = round(last_e + 0.4, 3)
t = max(t, last_e + 0.4) + 20.0
out["total"] = round(t, 3); out["totalF"] = round(t*FPS)
json.dump(out, open("public/data/vo_words.json", "w"), indent=0)
print("\n".join(report)); print("TOTAL", round(t,2), "s =", f"{int(t//60)}:{t%60:04.1f}")
