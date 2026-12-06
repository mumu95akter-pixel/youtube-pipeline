"""Warren Buffett: script words (wb.md narration) -> ASR word times, per chunk/section -> public/data/vo_words.json.
Times are scene-local seconds (start/end) and scene-local frames (round(sec*30)).
Global placement (breaths, inserted clips, cards) is done later in timeline.json."""
import json, re, difflib, subprocess
FPS = 30
txt = open("scripts/wb.md", encoding="utf-8").read().split("## The script", 1)[1].split("## CTR package", 1)[0]
txt = txt.replace("—", " ")
SEC = re.findall(r"^### .*?(\w+)\s*$", txt, flags=re.M); body_ = re.split(r"^### .*$", txt, flags=re.M)[1:]
parts = [None] + sum([[f"{i+1:02d}", SEC[i], body_[i]] for i in range(len(SEC))], [])
def norm(w):
    w = w.lower().replace("percent", "%").replace("favourite", "favorite").replace("’","'").replace("‘","'")
    return re.sub(r"[^a-z0-9'%]", "", w).strip("'")
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
out = {"fps": FPS, "rule": "frame = round(sec*30); times are scene-local", "scenes": []}
for i in range(1, len(parts), 3):
    n = int(parts[i]); title = parts[i+1].strip()
    body = re.sub(r"\[[^\]]*\]", "", parts[i+2])
    sw = body.split(); sn = [norm(x) for x in sw]
    keep = [k for k in range(len(sw)) if sn[k]]; sw = [sw[k] for k in keep]; sn = [sn[k] for k in keep]
    asr = json.load(open(f"out/warren-buffett/asr_{n}.json"))
    an = [norm(x[0]) for x in asr]
    d = dur(f"public/audio/n/Chunk{n}.wav")
    sm = difflib.SequenceMatcher(None, sn, an, autojunk=False)
    tim = [None]*len(sw)
    for t, a1, a2, b1, b2 in sm.get_opcodes():
        if t == "equal":
            for k in range(a2-a1): tim[a1+k] = (asr[b1+k][1], asr[b1+k][2])
        elif t == "replace" and b2 > b1:
            s0, e0 = asr[b1][1], asr[b2-1][2]; m = a2-a1
            for k in range(m): tim[a1+k] = (s0+(e0-s0)*k/m, s0+(e0-s0)*(k+1)/m)
    for k in range(len(sw)):
        if tim[k] is None:
            p = next((tim[j][1] for j in range(k-1,-1,-1) if tim[j]), 0.0)
            q = next((tim[j][0] for j in range(k+1,len(sw)) if tim[j]), d)
            tim[k] = (p, max(p, min(q, p+0.25)))
    words = [{"w": sw[k], "start": round(tim[k][0],3), "end": round(tim[k][1],3),
              "f0": round(tim[k][0]*FPS), "f1": round(tim[k][1]*FPS)} for k in range(len(sw))]
    # pauses between words >= 0.25s (cut points)
    pauses = [{"after": k, "after_word": sw[k], "start": words[k]["end"], "end": words[k+1]["start"]}
              for k in range(len(sw)-1) if words[k+1]["start"] - words[k]["end"] >= 0.25]
    out["scenes"].append({"scene": n, "file": f"audio/n/Chunk{n}.wav", "title": title,
        "duration": round(d,3), "frames": round(d*FPS), "words": words, "pauses": pauses})
    print(f"Chunk{n} {title:8} {d:6.2f}s words {len(sw):3d} pauses {len(pauses):2d} speech {words[0]['start']:.2f}-{words[-1]['end']:.2f}")
json.dump(out, open("public/data/vo_words.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("total VO", round(sum(s["duration"] for s in out["scenes"]),2), "s")
