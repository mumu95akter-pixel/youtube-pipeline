"""Split the VO into beats (one per sentence/clause, max 5s) -> out/warren-buffett/beats.json. Chunk-local seconds. Warren Buffett."""
import json, re
vo = json.load(open("public/data/vo_words.json", encoding="utf-8"))
beats = []
for sc in vo["scenes"]:
    W = sc["words"]; cur = []
    def flush():
        if cur: beats.append({"scene": sc["scene"], "text": " ".join(w["w"] for w in cur), "s": cur[0]["start"], "e": cur[-1]["end"], "w0": sc["words"].index(cur[0]), "w1": sc["words"].index(cur[-1])}); cur.clear()
    for i, w in enumerate(W):
        cur.append(w); span = w["end"] - cur[0]["start"]
        if re.search(r'[.?!]["”]?$', w["w"]) and span >= 1.2: flush()
        elif re.search(r'[,;:—]["”]?$', w["w"]) and span >= 3.0: flush()
        elif span >= 4.6: flush()
    flush()
out = []
for b in beats:
    if out and out[-1]["scene"] == b["scene"] and (b["e"] - b["s"] < 1.0) and (b["e"] - out[-1]["s"]) <= 5.4:
        out[-1]["text"] += " " + b["text"]; out[-1]["e"] = b["e"]; out[-1]["w1"] = b["w1"]
    else: out.append(b)
for i, b in enumerate(out): b["id"] = f'{b["scene"]:02d}-{sum(1 for x in out[:i] if x["scene"] == b["scene"]) + 1:02d}'
json.dump(out, open("out/warren-buffett/beats.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
for b in out: print(f'{b["id"]} {b["s"]:6.2f}-{b["e"]:6.2f} ({b["e"]-b["s"]:.1f}) {b["text"]}')
print(len(out), "beats; max", round(max(b["e"]-b["s"] for b in out), 2))
