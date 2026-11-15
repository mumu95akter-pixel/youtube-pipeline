"""Split the VO into beats: one per sentence/clause, max 5s -> out/jaden-smith/beats.json"""
import json, re
vo = json.load(open("public/data/vo_words.json", encoding="utf-8")); beats = []
for sc in vo["scenes"]:
    W = sc["words"]; cur = []
    def flush():
        if cur: beats.append({"scene": sc["n"], "text": " ".join(w["w"] for w in cur), "s": cur[0]["s"], "e": cur[-1]["e"], "w0": W.index(cur[0])}); cur.clear()
    for i, w in enumerate(W):
        cur.append(w)
        end_sent = re.search(r'[.?!]["”]?$', w["w"]) or w["w"].endswith(':')
        nxt = W[i+1] if i+1 < len(W) else None
        clause = re.search(r'[,;—]["”]?$', w["w"])
        span = w["e"] - cur[0]["s"]
        if end_sent and span >= 1.2: flush()
        elif clause and span >= 3.2: flush()
        elif span >= 4.6 and nxt and not re.match(r"^[a-z]", nxt["w"][:1] or "x") is None: flush()
        elif span >= 5.0: flush()
    flush()
# merge tiny beats (<1.2s) into previous in same scene
out = []
for b in beats:
    if out and out[-1]["scene"] == b["scene"] and (b["e"] - b["s"] < 1.0 or out[-1]["e"] - out[-1]["s"] < 1.0) and (b["e"] - out[-1]["s"]) <= 5.2:
        out[-1]["text"] += " " + b["text"]; out[-1]["e"] = b["e"]
    else: out.append(b)
for i, b in enumerate(out): b["id"] = f'{b["scene"]:02d}-{sum(1 for x in out[:i] if x["scene"]==b["scene"])+1:02d}'
json.dump(out, open("out/jaden-smith/beats.json", "w"), indent=0)
for b in out: print(f'{b["id"]} {b["s"]:7.2f}-{b["e"]:7.2f} ({b["e"]-b["s"]:.1f}) {b["text"]}')
print(len(out), "beats; max", max(b["e"]-b["s"] for b in out))
