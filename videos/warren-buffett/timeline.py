"""Master timeline (VO = clock; only cut: the unscripted "But" at the head of Chunk5, user 2026-12-06) -> public/data/timeline.json
6 VO chunks back to back; 🔊 bites inserted into speech pauses (VO paused, never cut, R4);
chapter cards before Promise / Plan / Tax / Gates (2.0 s each = 1 s near-silence then the swell, music.py);
1 s black before "Then, in July 2026, Gates got nothing."; final card hold; end screen 20 s.
Global seconds; frame = round(sec*30)."""
import json, re, unicodedata
FPS = 30
vo = json.load(open("public/data/vo_words.json", encoding="utf-8")); SC = {s["scene"]: s for s in vo["scenes"]}
def norm(w): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())
# R5-verified bites (out/warren-buffett/clip_timings.md): Buffett / Gates saying the line the narration just reported
BITES = [
 dict(key="tax_dodge", vid="SzsiPXLwCBI", a=58.30, b=62.10, scene=4, after="it is a terrific tax dodge.",
      line="If you want to give away all of your money, it's a terrific tax dodge.", who="Warren Buffett", src="Berkshire annual meeting · May 1, 2010"),
 dict(key="dynastic", vid="7NCpOfswLmk", a=747.45, b=751.80, scene=4, after="of a meritocracy.",
      line="Dynastic wealth, the enemy of a meritocracy, is on the rise.", who="Warren Buffett", src="Senate Finance Committee · Nov 14, 2007 · C-SPAN"),
 dict(key="cleared_up", vid="m96G5i9xoXs", a=45.20, b=50.00, scene=5, after="do a lot of talking.",
      line="Until it gets cleared up, I just don't think it makes sense to do a lot of talking.", who="Warren Buffett", src="CNBC · March 2026", pic="quote"),
 dict(key="gates_denial", vid="m96G5i9xoXs", a=149.45, b=157.65, scene=5, after="denied personal wrongdoing.",
      line="I apologize to other people who are drawn into this because of the mistake that I made. I did nothing illicit. I saw nothing illicit.", who="Bill Gates", src="Gates Foundation town hall, 2026 (as broadcast)", pic="quote"),
]
GAP_IN, GAP_OUT, BREATH, CARD, PRE, BLACK = 0.35, 0.40, 0.4, 2.0, 0.45, 1.0
CHAPTER = {2: "The Promise", 3: "The Plan", 4: "The Tax", 5: "The Gates Break"}
HEAD_TRIM = {5: 0.30}                              # Chunk5 "But" 0.06-0.25 s, silence 0.26-0.33 s (energy check)
BLACK_BEFORE = (5, "who he spent them with.")       # 1 s black, then "Then, in July 2026, Gates got nothing."
def idx_after(sc, phrase):
    W = SC[sc]["words"]; t = [norm(w["w"]) for w in W]; p = [norm(x) for x in phrase.split()]
    hits = [i for i in range(len(t)) if t[i:i+len(p)] == p]
    if len(hits) != 1: raise SystemExit(f"anchor not unique/not found: {sc} {phrase} {hits}")
    return hits[0] + len(p) - 1
t = 0.0; scenes, inserts, cards, words = [], [], [], []
for n in range(1, 7):
    s = SC[n]; W = s["words"]; end_local = s["duration"]
    if n == 1: t += 0.20
    elif n in CHAPTER:
        t += BREATH; cards.append(dict(kind="chapter", scene=n, text=CHAPTER[n], start=round(t, 3), end=round(t + CARD, 3))); t += CARD + PRE
    else: t += 1.0                                   # Close: no card, a slow breath
    cuts = []
    for b in [b for b in BITES if b["scene"] == n]:
        i = idx_after(n, b["after"]); nxt = W[i+1]["start"] if i + 1 < len(W) else end_local
        cuts.append((round(min((W[i]["end"] + nxt) / 2, W[i]["end"] + 0.25), 3), "bite", b))
    if n == BLACK_BEFORE[0]:
        i = idx_after(n, BLACK_BEFORE[1]); cuts.append((round((W[i]["end"] + W[i+1]["start"]) / 2, 3), "black", None))
    cuts.sort(key=lambda x: x[0]); segs = []; pos = 0.0
    for c, kind, b in cuts:
        segs.append(dict(at=round(t, 3), frm=round(pos, 3), len=round(c - pos, 3))); t += c - pos
        if kind == "bite":
            d = b["b"] - b["a"]; hold = max(d, 3.0); t += GAP_IN
            inserts.append(dict(b, start=round(t, 3), end=round(t + hold, 3), audio_end=round(t + d, 3), dur=round(d, 3))); t += hold + GAP_OUT
        else:
            t += 0.3; cards.append(dict(kind="black", scene=n, start=round(t, 3), end=round(t + BLACK, 3))); t += BLACK + 0.2
        pos = c
    if pos < end_local - 0.01: segs.append(dict(at=round(t, 3), frm=round(pos, 3), len=round(end_local - pos, 3))); t += end_local - pos
    if n in HEAD_TRIM:                               # skip the head inside the silence; the timeline keeps its place (pause before "For 20 years")
        h = HEAD_TRIM[n]; segs[0] = dict(at=round(segs[0]["at"] + h, 3), frm=round(segs[0]["frm"] + h, 3), len=round(segs[0]["len"] - h, 3))
    def g(x):
        x = max(x, segs[0]["frm"])                   # words aligned inside a trimmed head start at the cut
        for sg in segs:
            if sg["frm"] - 1e-6 <= x <= sg["frm"] + sg["len"] + 1e-6: return round(sg["at"] + x - sg["frm"], 3)
        return None
    for w in W: words.append(dict(scene=n, w=w["w"], s=g(w["start"]), e=g(min(w["end"], end_local))))
    scenes.append(dict(scene=n, title=s["title"], file=s["file"], offset=round(segs[0]["at"], 3), end=round(t, 3), segments=segs))
fin = round(t, 3); t += 3.6                          # final card (big $157B + caption) holds 1 s longer than any card
cards.append(dict(kind="final_hold", scene=6, start=fin, end=round(t, 3)))
cards.append(dict(kind="endscreen", scene=6, start=round(t, 3), end=round(t + 20.0, 3))); t += 20.0
out = dict(fps=FPS, rule="frame = round(sec*30); global seconds", total=round(t, 3), frames=round(t * FPS), scenes=scenes, inserts=inserts, cards=cards, words=words)
json.dump(out, open("public/data/timeline.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for s in scenes: print(f"scene_{s['scene']:02d} {s['offset']:7.2f}-{s['end']:7.2f} segs {len(s['segments'])}")
for b in inserts: print(f"  BITE {b['key']:13s} {b['start']:7.2f} audio {b['dur']:5.2f}s hold {b['end']-b['start']:5.2f}s")
for c in cards: print(f"  CARD {c['kind']:10s} {c['start']:7.2f}-{c['end']:7.2f} {c.get('text','')}")
print("total", out["total"], "s =", out["frames"], "frames =", f"{int(t//60)}:{t%60:04.1f}")
