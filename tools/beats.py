"""Split the VO into beats (B1): one per sentence/clause, max 5 s.
public/data/vo_words.json -> public/data/beats.json  [{id, scene, start, end, f0, f1, text}]
A beat runs from its first word to the first word of the next beat (the last beat of a scene runs
to the next scene's first word, so the picture never goes empty between scenes).
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = json.load(open(os.path.join(ROOT, "public", "data", "vo_words.json"), encoding="utf-8"))
MAX = 5.0
FPS = V["fps"]


def split(ws):
    """ws: words of one sentence -> list of word lists, each <= MAX s (by gstart..gend)."""
    if ws[-1]["gend"] - ws[0]["gstart"] <= MAX or len(ws) < 4:
        return [ws]
    # prefer a clause break (comma/semicolon/colon/dash) closest to the middle, else the longest pause near it
    mid = (ws[0]["gstart"] + ws[-1]["gend"]) / 2
    cands = []
    for i in range(1, len(ws) - 1):
        w = ws[i - 1]["word"]
        pause = ws[i]["gstart"] - ws[i - 1]["gend"]
        clause = w.endswith((",", ";", ":", "—", "-"))
        score = abs(ws[i]["gstart"] - mid) - (1.5 if clause else 0) - pause * 2
        if i >= 2 and len(ws) - i >= 2:
            cands.append((score, i))
    i = min(cands)[1] if cands else len(ws) // 2
    return split(ws[:i]) + split(ws[i:])


def main():
    scenes = {}
    for w in V["words"]:
        scenes.setdefault(w["scene"], []).append(w)
    beats = []
    order = [s["scene"] for s in V["scenes"]]
    for sc in order:
        ws, cur = scenes[sc], []
        sents = []
        for w in ws:
            cur.append(w)
            if w["word"].rstrip('"\'”’)').endswith((".", "?", "!")):
                sents.append(cur)
                cur = []
        if cur:
            sents.append(cur)
        for s in sents:
            for part in split(s):
                beats.append({"scene": sc, "start": part[0]["gstart"], "wend": part[-1]["gend"],
                              "text": " ".join(x["word"] for x in part)})
    import re as _re
    beats = [b for b in beats if _re.search(r"[A-Za-z0-9]", b["text"])]   # drop ASR punctuation-only "words"
    for i, b in enumerate(beats):
        nxt = beats[i + 1]["start"] if i + 1 < len(beats) else b["wend"]
        b["end"] = round(nxt, 3)
        b["id"] = f"{b['scene'][-2:]}-{sum(1 for x in beats[:i + 1] if x['scene'] == b['scene']):02d}"
        b["f0"], b["f1"] = round(b["start"] * FPS), round(b["end"] * FPS)
    json.dump(beats, open(os.path.join(ROOT, "public", "data", "beats.json"), "w", encoding="utf-8"), indent=0,
              ensure_ascii=False)
    long_ = [b for b in beats if b["wend"] - b["start"] > MAX]
    print(f"{len(beats)} beats; spoken length > {MAX}s: {len(long_)}; "
          f"avg {sum(b['wend'] - b['start'] for b in beats) / len(beats):.1f}s")
    return beats


if __name__ == "__main__":
    main()
