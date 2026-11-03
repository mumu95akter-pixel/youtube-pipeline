"""Align exact script words to ASR word times, lay the 12 scene WAVs on one timeline -> public/data/vo_words.json.
Gaps: 0.6s breath between scenes; before each chapter title 1.2s (last 1.0s black before 04/07/09) + title 1.8s + 0.6s breath.
After scene 01: 0.5s, video title card 2.6s, then the chapter-02 title as above."""
import json, re, difflib, subprocess
FPS = 30
TITLES = {2:"The Most Famous Hotel in America",3:"Thirty Minutes",4:"The Number",5:"Why He Bought It",6:"Ivana's Plaza",7:"1990",
          8:"Bankruptcy",9:"The Man Behind the Wall",10:"The Allowance",11:"The Mona Lisa, Resold"}
BLACK = {4, 7, 9}
txt = open("scripts/trump-plaza-script-v2.txt", encoding="utf-8").read().split("CTR: TITLE OPTIONS")[0]
parts = re.split(r"=== scene_(\d\d)\.wav : (.+?) ===", txt)
script = {int(parts[i]): parts[i+2].strip().replace("=", "").strip() for i in range(1, len(parts), 3)}
NUM = {"80s":"eighties","eighties":"eighties","1":"one"}
def norm(w):
    w = w.lower().replace("’", "'").replace("‘","'")
    w = re.sub(r"[^a-z0-9']", "", w).strip("'")
    return NUM.get(w, w)
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
out = {"fps": FPS, "rule": "frame = round(sec*30)", "gap_breath": 0.6, "pre_title": 1.2, "title_dur": 1.8, "scenes": [], "cards": []}
t = 0.0; report = []
for n in range(1, 13):
    f = f"public/audio/scene_{n:02d}.wav"; d = dur(f)
    if n == 2:  # video title card after scene 01
        t += 0.5; out["cards"].append({"kind": "video_title", "text": "How Donald Trump Lost His $407 Million Plaza Hotel", "start": round(t,3), "end": round(t+2.6,3)}); t += 2.6
    if n in TITLES:
        pre = 0.6 if n == 2 else 1.2
        if n in BLACK: out["cards"].append({"kind": "black", "start": round(t+pre-1.0,3), "end": round(t+pre,3)})
        t += pre; out["cards"].append({"kind": "chapter", "scene": n, "text": TITLES[n], "start": round(t,3), "end": round(t+1.8,3)}); t += 1.8 + 0.6
    elif n > 1: t += 0.6
    asr = json.load(open(f"out/trump-plaza/asr_{n:02d}.json"))
    sw = script[n].split(); a = [norm(x[0]) for x in asr]; b = [norm(x) for x in sw]
    sm = difflib.SequenceMatcher(None, b, a, autojunk=False)
    tim = [None]*len(sw); matched = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2-i1): tim[i1+k] = (asr[j1+k][1], asr[j1+k][2]); matched += 1
        elif tag == "replace" and j2 > j1:  # spread the ASR span over the script words
            s0, e0 = asr[j1][1], asr[j2-1][2]; m = i2-i1
            for k in range(m): tim[i1+k] = (s0+(e0-s0)*k/m, s0+(e0-s0)*(k+1)/m)
    # fill unmatched by interpolation between neighbours
    for i in range(len(sw)):
        if tim[i] is None:
            p = next((tim[j][1] for j in range(i-1,-1,-1) if tim[j]), 0.0)
            q = next((tim[j][0] for j in range(i+1,len(sw)) if tim[j]), d)
            tim[i] = (p, max(p, min(q, p+0.25)))
    missing = [" ".join(b[i1:i2]) for tag,i1,i2,j1,j2 in sm.get_opcodes() if tag == "delete" and i2-i1 >= 3]
    words = [{"w": w, "s": round(t+s,3), "e": round(t+e,3), "sf": round((t+s)*FPS), "ef": round((t+e)*FPS)} for w,(s,e) in zip(sw, tim)]
    out["scenes"].append({"n": n, "file": f"audio/scene_{n:02d}.wav", "offset": round(t,3), "offsetF": round(t*FPS), "dur": round(d,3), "durF": round(d*FPS), "words": words})
    report.append(f"scene {n:02d} @ {t:7.2f}s dur {d:5.2f} script {len(sw)} asr {len(a)} matched {matched} ({100*matched//len(sw)}%) missing>=3: {missing}")
    t += d
t += 20.0  # end screen ~20s after "See you next time." (scene 12 tail already included)
out["total"] = round(t, 3); out["totalF"] = round(t*FPS)
json.dump(out, open("public/data/vo_words.json", "w"), indent=0)
print("\n".join(report)); print("TOTAL", round(t,2), "s =", f"{int(t//60)}:{t%60:04.1f}")
