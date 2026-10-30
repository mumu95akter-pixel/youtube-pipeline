"""Build the edit plan for "Sir Patrick Stewart Has Died at 86. The Life Behind the Captain" -> renders/stewart.json

Inputs (all local; nothing here touches YouTube):
  public/audio/scene_01..12.wav          per-scene voiceover, never sped up or trimmed
  public/audio/music_{emotional,heroic,stage}.mp3
  public/clips/scene_XX_NN.mp4           pre-cut clips with 0.5s handles
  public/assets/stewart/scene-NN/*       images, stock video, sfx
  out/stewart/words_NN.json pauses_NN.json clip_words.json clips.json sfx.json   (ASR + librosa caches)

The voice files are placed in order on one timeline (0.6s breath between scenes, 1.2s before a chapter title).
Clip audio bites are dropped into the narration at sentence ends: the voice is cut at the librosa pause
and a gap the length of the bite is inserted, so voice and bite never overlap.

Usage: py stewart_build.py
"""
import json
import math
import os
import re
import subprocess

import soundfile as sf

import voice_sync

OUT = "out/stewart"
FPS = 30
GAP = 600
GAP_TITLE = 1200
TITLE_MS = 1800
BITE_LEAD, BITE_TAIL = 300, 450
TOL = 300

names = {1: "Cold open", 2: "What happened", 3: "Mirfield", 4: "The Stage Years", 5: "Almost Not Picard", 6: "Make It So",
         7: "Professor X", 8: "Sir Patrick", 9: "Patrick and Ian", 10: "The Last Act", 11: "The tributes", 12: "Engage"}
TITLED = {3, 4, 5, 6, 7, 8, 9, 10}
BLACK_GAP = {3, 11}  # one second of black before these

WORDS = {n: json.load(open(f"{OUT}/words_{n:02d}.json")) for n in range(1, 13)}
PAUSES = {n: json.load(open(f"{OUT}/pauses_{n:02d}.json")) for n in range(1, 13)}
CLIPW = json.load(open(f"{OUT}/clip_words.json")) if os.path.exists(f"{OUT}/clip_words.json") else {}
SFXC = json.load(open(f"{OUT}/sfx.json"))
DUR = {n: int(sf.info(f"public/audio/scene_{n:02d}.wav").duration * 1000) for n in range(1, 13)}
missing = []


def tok(s):
    return voice_sync.tokens(s)


def find(n, phrase, nth=0):
    want = tok(phrase)
    toks = [w[0] for w in WORDS[n]]
    hits = [i for i in range(len(toks) - len(want) + 1) if toks[i:i + len(want)] == want]
    if len(hits) <= nth:
        missing.append((n, phrase))
        return None
    i = hits[nth]
    return WORDS[n][i][1], WORDS[n][i + len(want) - 1][2]


def pause_after(n, end_ms):
    for a, b in PAUSES[n]["pauses"]:
        if end_ms - 150 <= a <= end_ms + 700:
            return (a + b) // 2
    return end_ms + 200


def snap(n, t):
    c = [(a + b) // 2 for a, b in PAUSES[n]["pauses"]]
    best = min(c, key=lambda x: abs(x - t), default=None)
    return best if best is not None and abs(best - t) <= TOL else t


# ------------------------------------------------------------------ clip catalogue
def lufs(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    return float(m[-1])


LU = json.load(open(f"{OUT}/lufs.json")) if os.path.exists(f"{OUT}/lufs.json") else {}
for f in [f"audio/scene_{n:02d}.wav" for n in range(1, 13)] + ["audio/music_emotional.mp3", "audio/music_heroic.mp3", "audio/music_stage.mp3"]:
    if f not in LU:
        LU[f] = lufs("public/" + f)
json.dump(LU, open(f"{OUT}/lufs.json", "w"))
TARGET = -18.0
g = lambda f: 10 ** ((TARGET - LU[f]) / 20)

CLIPS = {c["file"]: c for c in json.load(open(f"{OUT}/clips.json"))}
# where Stewart is actually on screen / usable window inside each file (ms): file starts 0.5s before the verified cut
BITEWIN = {  # (first, last) word index kept for each bite, from out/stewart/clip_words.json
    "scene_05_01": (0, 33), "scene_10_02": (0, 18), "scene_09_04": (0, 22), "scene_08_02": (0, 15),
    "scene_03_02": (0, 18), "scene_04_02": (0, 25), "scene_12_01": (0, 17),
}
CLIPWIN = {
    "scene_01_03": (6800, 3800), "scene_07_01": (0, 3000), "scene_06_03": (0, 2900), "scene_07_03": (2500, 3000),
}


def clip_item(n, k, opts=None):
    name = f"scene_{n:02d}_{k:02d}"
    c = CLIPS[f"clips/{name}.mp4"]
    dur = int((c["end"] - c["start"]) * 1000)
    ins, ln = CLIPWIN.get(name, (500, dur))
    d = dict(type="video", file=f"clips/{name}.mp4", in_ms=ins, play_ms=ln, grade="archive", w=1920, h=1080, ref=name)
    d.update(opts or {})
    return d


def img_item(n, name, opts=None):
    from PIL import Image
    files = [f for f in os.listdir(f"public/assets/stewart/scene-{n:02d}") if f.startswith(name)]
    f = f"assets/stewart/scene-{n:02d}/{files[0]}"
    w, h = Image.open("public/" + f).size
    d = dict(type="image", file=f, w=w, h=h, ref=f"scene-{n:02d}/{files[0]}")
    d.update(opts or {})
    return d


def stock_item(n, k, opts=None):
    f = f"assets/stewart/scene-{n:02d}/stock-{k:02d}.mp4"
    d = dict(type="video", file=f, in_ms=0, play_ms=9000, grade=None, w=1920, h=1080, ref=f"scene-{n:02d}/stock-{k:02d}", stock=True)
    d.update(opts or {})
    return d


def media(ref, n):
    kind, rest = ref.split(":", 1)
    if kind == "c":
        return clip_item(n, int(rest))
    if kind == "i":
        return img_item(n, rest)
    if kind == "s":
        return stock_item(n, int(rest))
    if kind == "X":  # image from another scene: X:11/img-05
        sc, nm = rest.split("/")
        return img_item(int(sc), nm)
    raise ValueError(ref)


# ------------------------------------------------------------------ the edit
# media: (ref, anchor phrase or None, opts)   ins: bites/montage at sentence ends   tail: after the last word
# ov: (kind, anchor phrase, dur_ms, offset_ms, params)
SC = {
    1: dict(cut=3.8, grade="warm", push=True,
            media=[("c:01", None, {"push": True}), ("c:02", "captain jean luc picard", {"push": True}),
                   ("c:03", "professor x", {"push": True}), ("c:04", "shakespeare actors", {"push": True}),
                   ("i:img-05", "but when hollywood came calling", {}), ("i:img-03", "the creator of star trek", {}),
                   ("i:img-01", "and his best friend", {}), ("i:img-02", "this week mckellen", {}),
                   ("i:img-04", "amuse this is senpai", {})],
            ins=[("come back to", "black", None)],
            tail=[("title", 4800)],
            ov=[("name", "ian mckellen", 3600, 0, dict(name="Ian McKellen", role="Actor, friend of 50 years")),
                ("goldmark", "one line we'll come back to", 4200, 0, dict(text="One line we'll come back to.")),
                ("caption", "almost everyone told him no", 3200, 0, dict(text="Almost everyone told him no.", key=True))]),
    2: dict(cut=6.0, grade="warm", vig=0.5, pool=["X:11/img-05", "X:12/img-01", "X:12/img-04"],
            media=[("c:01", None, {}), ("X:11/img-05", "in the loving care", {}), ("c:02", "and they described", {}),
                   ("X:12/img-01", "live music and laughter", {})],
            ins=[], tail=[],
            ov=[("quote", "in the loving care", 7600, -300, dict(text="\u201Cin the loving care of his beloved wife Sunny,\nfollowing a brief and poignant journey with\nAlzheimer\u2019s Disease and Lewy Body Dementia.\u201D", attr="The Stewart family", size=56, scrim=0.8)),
                ("name", "wife sunny", 3200, 0, dict(name="Sunny Ozell", role="Singer, his wife since 2013")),
                ("quote", "he has been held", 8200, -200, dict(text="\u201CHe has been held in the warm embrace of family and friends,\nsurrounded by live music, prayer, tears, laughter.\u201D", attr="The Stewart family", size=54, scrim=0.8))]),
    3: dict(cut=6.0, grade="warm", vig=0.66, grain=0.10,
            media=[("s:02", None, {}), ("i:img-11", "the family had very little money", {"paper": True}),
                   ("c:01", "his father alfred", {}), ("i:img-10", "young patrick listened", {"paper": True}),
                   ("s:01", "it took him decades", {}), ("i:img-08", "his escape came from a teacher", {"paper": True}),
                   ("c:04", "an english teacher", {}), ("i:img-01", "at 15", {}), ("c:03", "speaking out for refuge", {})],
            ins=[("now call ptsd", "bite", "c:02")],
            tail=[],
            ov=[("map", "patrick stewart was born", 5600, 400, dict(map="uk")),
                ("location", "patrick stewart was born", 5600, 4800, dict(text="Mirfield, West Yorkshire")),
                ("caption", "he'd sneak off to theater rehearsals", 4200, 0, dict(text="Sneaking off to rehearsals.", key=True))]),
    4: dict(cut=5.0, grade="warm", vig=0.72, grain=0.10,
            media=[("i:img-05", None, {}), ("s:01", "bristol old vic", {}), ("c:01", "he trained", {}),
                   ("i:img-01", "and at around 19", {}), ("i:img-10", "he was told", {}),
                   ("c:03", "he worried", {}), ("i:img-07", "instead he became", {}), ("i:img-03", "in 1966", {}),
                   ("i:img-09", "he played kings", {}), ("i:img-11", "hollywood was never", {}), ("s:02", "and then he gave a reading", {})],
            ins=[("went completely bald", "bite", "c:02")],
            tail=[],
            ov=[("location", "bristol old vic", 4200, 0, dict(text="Bristol", row=0)),
                ("location", "royal shakespeare company", 4600, 0, dict(text="Stratford-upon-Avon", row=0)),
                ("timeline", "he trained", 38000, 0, dict(items=[dict(year="1940", label="Born in Mirfield", at=600), dict(year="~1959", label="Bald at 19", at=0, anchor="went completely bald"), dict(year="1966", label="Royal Shakespeare Company", at=0, anchor="royal shakespeare company")]))]),
    5: dict(cut=4.6, cut_fast=2.8, fast_at="stewart went anyway", grade="warm", vig=0.5,
            media=[("i:img-01", None, {}), ("s:01", "in the mid 80s", {}), ("i:img-02", "robert justman", {}),
                   ("c:04", "he went back to the studio", {}), ("i:img-04", "not everyone agreed", {}),
                   ("i:img-05", "then there was his friend", {}), ("c:03", "stewart went anyway", {}),
                   ("c:05", "reportedly didn't even unpack", {}), ("i:img-03", "in 1987", {})],
            ins=[("a french captain", "bite", "c:01")],
            tail=[],
            ov=[("location", "ucla", 4200, 0, dict(text="UCLA, Los Angeles")),
                ("map", "a literature reading", 5200, 0, dict(map="arc")),
                ("name", "robert justman", 3400, 0, dict(name="Robert Justman", role="Star Trek producer")),
                ("name", "gene roddenberry", 3400, 0, dict(name="Gene Roddenberry", role="Creator of Star Trek")),
                ("stat", "it ran for seven seasons", 5600, 0, dict(to=178, text="Episodes", sub="7 seasons")),
                ("caption", "a bald middle aged shakespeare actor", 3600, 0, dict(text="A bald, middle-aged Shakespeare actor\nplaying a French captain?", key=True))]),
    6: dict(cut=2.5, grade="warm", vig=0.5, grain=0.10,
            media=[("c:01", None, {"scan": True}), ("i:img-04", "he was a diplomat", {}), ("c:03", "he read books", {}),
                   ("i:img-03", "stuart played him", {}), ("c:04", "decades later", {}), ("c:02", "even his face palm", {"scan": True}),
                   ("i:img-02", "the show became four films", {}), ("i:img-05", "including first contact", {}),
                   ("i:img-01", "and a whole generation", {}), ("s:01", "which is a strange gift", {}), ("c:01", "from a man", {"scan": True})],
            ins=[], tail=[],
            ov=[("kinetic", "make it so", 1700, -150, dict(text="Make it so.")),
                ("kinetic", "engage", 1700, -150, dict(text="Engage."))]),
    7: dict(cut=3.0, grade="warm", vig=0.5,
            media=[("c:01", None, {}), ("i:img-04", "he played xavier", {}), ("i:img-01", "opposite a young australian", {}),
                   ("c:03", "watching logan", {}), ("i:img-05", "stewart said jackman", {}), ("c:04", "he came back", {}),
                   ("i:img-02", "two franchises", {}), ("c:02", "and in between", {}), ("i:img-03", "seth macfarlane", {})],
            ins=[], tail=[],
            ov=[("name", "hugh jackman", 3400, 0, dict(name="Hugh Jackman", role="Wolverine")),
                ("name", "seth macfarlane", 3400, 0, dict(name="Seth MacFarlane", role="Creator, American Dad")),
                ("stat", "across five x men films", 4800, 0, dict(to=5, text="X-Men films")),
                ("quote", "a great writer", 4800, -200, dict(text="\u201Ca great writer sound masterful.\u201D", attr="Seth MacFarlane", size=76, scrim=0.55))]),
    8: dict(cut=5.0, grade="warm", vig=0.6, pool=["X:4/img-09", "X:4/img-07", "X:9/img-04"],
            media=[("i:img-07", None, {}), ("c:01", "a grammy for narrating", {}), ("X:4/img-09", "a tony nomination", {}),
                   ("i:img-01", "in 2010", {}), ("s:01", "sir patrick", {})],
            ins=[], tail=[("solo", 2000), ("bite", "c:02")],
            ov=[("awards", "two olivier awards", 14500, 0, dict(items=[dict(title="2 Olivier Awards", sub="Antony and Cleopatra \u00B7 Hamlet", at=0),
                                                                  dict(title="Grammy", sub="Narrating Peter and the Wolf", at=4600),
                                                                  dict(title="Tony nomination", sub="Macbeth", at=7600)]))]),
    9: dict(cut=5.0, grade="golden", vig=0.5,
            media=[("i:img-02", None, {}), ("c:02", "they did waiting for godot", {}), ("i:img-04", "took it to broadway", {}),
                   ("c:01", "off screen", {}), ("c:03", "off screen he was", {}),
                   ("i:img-03", "that same year", {}), ("c:05", "the man who officiated", {})],
            ins=[("his best friend", "bite", "c:04"), ("fell for them completely", "montage", None)],
            tail=[],
            ov=[("location", "broadway", 4200, 0, dict(text="Broadway, New York")),
                ("name", "sonny ozell", 3400, 0, dict(name="Sunny Ozell", role="Singer"))]),
    10: dict(cut=4.0, grade="warm", vig=0.5,
             media=[("X:5/img-03", None, {}), ("i:img-10", "he went back to the bridge", {}), ("c:01", "star trek picard ran", {}),
                    ("i:img-12", "ended with the next generation", {}), ("X:3/img-10", "during the 2020 lockdown", {}),
                    ("i:img-08", "a shakespeare sonnet a day", {}), ("i:img-09", "in 2023", {}),
                    ("c:03", "this year he voiced", {}), ("i:img-04", "opposite hugh jackman", {}), ("i:img-12", "and there's one more", {}),
                    ("i:img-02", "he returns as charles xavier", {})],
             ins=[("keep people company", "bite", "c:02")],
             tail=[("hold", 3000)],
             ov=[("timeline", "during the 2020 lockdown", 31000, 0, dict(items=[dict(year="2020", label="A sonnet a day", at=0), dict(year="2023", label="Making It So", at=0, anchor="memoir"), dict(year="2026", label="The Sheep Detectives", at=0, anchor="this year he voiced"), dict(year="Dec 18", label="Avengers: Doomsday", at=0, anchor="december 18th")]))]),
    11: dict(cut=7.0, grade="warm", vig=0.55,
             media=[("X:7/img-01", None, {}), ("i:img-02", "jonathan frakes", {}), ("i:img-03", "william shatner", {}),
                    ("i:img-01", "and ian mckellen said", {}), ("X:9/img-02", "then mckellen went back", {})],
             ins=[], tail=[],
             ov=[("name", "hugh jackman wrote", 2800, 0, dict(name="Hugh Jackman", role="Actor")),
                 ("quote", "we lost one of the greats", 7800, -200, dict(text="\u201CWe lost one of the greats of stage and screen today.\nI learned so much from him.\nI will miss you, Patrick Stewart, all of my days.\u201D", attr="Hugh Jackman", size=60)),
                 ("name", "jonathan frakes his number one", 2800, 0, dict(name="Jonathan Frakes", role="Commander Riker")),
                 ("quote", "there is no one on this planet", 6000, -200, dict(text="\u201CThere is no one on this planet that I have\nacted with or directed more often.\u201D", attr="Jonathan Frakes", size=62)),
                 ("name", "william shatner the original", 2800, 0, dict(name="William Shatner", role="Captain Kirk")),
                 ("quote", "a friend a colleague", 5600, -200, dict(text="\u201Ca friend, a colleague,\nand a magnificent actor.\u201D", attr="William Shatner", size=72)),
                 ("quote", "which made him a man", 7600, -300, dict(text="\u201Cwhich made him a man to rely on,\nto admire and in my case, love.\u201D", attr="Ian McKellen", size=68)),
                 ("quote", "thank goodness for us all", 7200, -300, dict(text="\u201CThank goodness for us all that he did.\u201D", attr="Ian McKellen", size=84, gold=True, scrim=0.7))]),
    12: dict(cut=4.5, grade="golden", vig=0.55, grain=0.09,
             media=[("i:img-01", None, {"push": True}), ("s:01", "went bald at 19", {}), ("c:02", "his family asked", {}),
                    ("i:img-04", "and they ended their statement", {}), ("i:img-05", "our thoughts are with sonny", {}),
                    ("i:img-02", "tell us your favorite", {})],
             ins=[("not to go", "bite", "c:01")],
             tail=[("engage", 7000), ("end", 9500)],
             ov=[("quote", "an enduring reminder", 6400, -2600, dict(text="\u201Cthe peace on his face,\nan enduring reminder of his invincible grace.\u201D", attr="The Stewart family", size=62))]),
}
# cold-open-mirror: scene 12 uses the same push-in style as scene 1

# ------------------------------------------------------------------ timeline


class Scene:
    pass


S = {}
cursor = 0
prev = None
for n in range(1, 13):
    cfg = SC[n]
    s = Scene()
    s.n = n
    s.cfg = cfg
    s.gap = 0 if n == 1 else (GAP_TITLE if (n in TITLED or n in BLACK_GAP) else GAP)
    s.gap_start = cursor
    s.voice0 = cursor + s.gap
    # inserts (cut points in source ms, gap length out)
    s.cuts = []
    for phrase, kind, ref in cfg["ins"]:
        w = find(n, phrase)
        if not w:
            continue
        cut = pause_after(n, w[1])
        if kind == "bite":
            media_ref = ref
            item = clip_item(n, int(ref.split(":")[1]))
            words = CLIPW.get(os.path.basename(item["file"]), [])
            k = os.path.basename(item["file"])[:-4]
            if k in BITEWIN:
                words = words[BITEWIN[k][0]:BITEWIN[k][1] + 1]
            if words:
                a = max(0, words[0][1] - 250)
                b = words[-1][2] + 300
            else:
                a, b = 500, 500 + item["play_ms"]
            length = b - a
            s.cuts.append(dict(src=cut, gap=BITE_LEAD + length + BITE_TAIL, kind="bite", item=item, in_ms=a, len=length, words=words))
        elif kind == "montage":
            s.cuts.append(dict(src=cut, gap=9000, kind="montage"))
        elif kind == "black":
            s.cuts.append(dict(src=cut, gap=1000, kind="black"))
    s.cuts.sort(key=lambda c: c["src"])
    s.ins_total = sum(c["gap"] for c in s.cuts)
    s.voice_end = s.voice0 + DUR[n] + s.ins_total
    s.tail_ms = sum(t[1] if t[0] != "bite" else 0 for t in cfg["tail"])
    # bite tail: length depends on the clip
    s.tails = []
    t0 = s.voice_end
    for kind, *rest in cfg["tail"]:
        if kind == "bite":
            item = clip_item(n, int(rest[0].split(":")[1]))
            words = CLIPW.get(os.path.basename(item["file"]), [])
            k = os.path.basename(item["file"])[:-4]
            if k in BITEWIN:
                words = words[BITEWIN[k][0]:BITEWIN[k][1] + 1]
            a = max(0, words[0][1] - 250) if words else 500
            b = words[-1][2] + 300 if words else 500 + item["play_ms"]
            ln = b - a
            s.tails.append(dict(kind="bite", start=t0, dur=BITE_LEAD + ln + BITE_TAIL, item=item, in_ms=a, len=ln, words=words))
            t0 += BITE_LEAD + ln + BITE_TAIL
        else:
            s.tails.append(dict(kind=kind, start=t0, dur=rest[0]))
            t0 += rest[0]
    s.end = t0
    S[n] = s
    cursor = s.end


def T(n, src):
    s = S[n]
    return s.voice0 + src + sum(c["gap"] for c in s.cuts if c["src"] <= src)


def phrase_t(n, phrase, nth=0):
    w = find(n, phrase, nth)
    return (T(n, w[0]), T(n, w[1]) if True else None) if w else (None, None)


# ------------------------------------------------------------------ voice segments
voice = []
for n in range(1, 13):
    s = S[n]
    pos, out = 0, s.voice0
    for c in s.cuts:
        voice.append(dict(file=f"audio/scene_{n:02d}.wav", src_start=pos, src_end=c["src"], out_start=out, gain=round(g(f"audio/scene_{n:02d}.wav"), 4)))
        out += c["src"] - pos + c["gap"]
        pos = c["src"]
    voice.append(dict(file=f"audio/scene_{n:02d}.wav", src_start=pos, src_end=DUR[n], out_start=out, gain=round(g(f"audio/scene_{n:02d}.wav"), 4)))
voice = [v for v in voice if v["src_end"] - v["src_start"] > 50]

# ------------------------------------------------------------------ slots
slots = []
overlays = []
chapters = []
moves = ["in", "panL", "out", "panR", "rise"]
mv = 0
used_refs = set()
use_count = {}
last_used = {}


def addslot(start, end, item, scene_grade, **extra):
    global mv
    d = dict(item)
    d.update(extra)
    d["start"], d["end"] = int(start), int(end)
    if d["type"] == "image":
        d["move"] = moves[mv % len(moves)]
        mv += 1
        d["grade"] = scene_grade
    elif d["type"] == "video":
        d["grade"] = d.get("grade") or scene_grade
    d.setdefault("fade", 14)
    d.pop("_auto", None)
    d.pop("stock", None)
    slots.append(d)
    used_refs.add(d.get("ref"))
    use_count[d.get("ref")] = use_count.get(d.get("ref"), 0) + 1
    last_used[d.get("ref")] = len(slots)


def out_pauses(n):
    s = S[n]
    res = []
    for a, b in PAUSES[n]["pauses"]:
        m = (a + b) // 2
        if not any(c["src"] - 50 <= m <= c["src"] + 50 for c in s.cuts):
            res.append(T(n, m))
    return res


def snap_out(n, t):
    c = out_pauses(n)
    best = min(c, key=lambda x: abs(x - t), default=None)
    return best if best is not None and abs(best - t) <= TOL else t


def filler(n, cfg):
    d_ = f"public/assets/stewart/scene-{n:02d}"
    pool = sorted(f for f in os.listdir(d_) if f.startswith("img-")) if os.path.isdir(d_) else []
    cands = [img_item(n, f.rsplit(".", 1)[0]) for f in pool]
    cands += [media(r, n) for r in cfg.get("pool", [])]
    if not cands:
        return None
    pick = min(cands, key=lambda c: (use_count.get(c["ref"], 0), last_used.get(c["ref"], -1)))
    c = dict(pick, _auto=True)
    return c


def split(n, a, b, it, cfg, fast_t):
    """cut a window [a,b) into pieces: clips never freeze long, stills never sit past a maximum"""
    res = []
    cut = cfg["cut_fast"] if (fast_t and a >= fast_t) else cfg["cut"]
    while b - a > 80:
        if it["type"] == "video":
            play = it["play_ms"]
            e = a + play + 300 if b - a > play + 800 else b
        else:
            mx = max(7500, int(cut * 1700))
            if b - a > mx:
                e = snap_out(n, a + int(cut * 1000))
                e = max(a + 2600, min(e, b - 2600))
            else:
                e = b
        res.append((a, e, it))
        a = e
        if b - a > 80:
            nxt = filler(n, cfg)
            it = nxt if nxt else it
    return res


for n in range(1, 13):
    s, cfg = S[n], S[n].cfg
    gr = cfg["grade"]
    fast_t = None
    if cfg.get("fast_at"):
        w = find(n, cfg["fast_at"])
        fast_t = T(n, w[0]) if w else None
    items = []
    for ref, at, opts in cfg["media"]:
        it = media(ref, n)
        it.update(opts)
        used_refs.add(it["ref"])
        if at is None:
            st = s.gap_start if n not in BLACK_GAP else s.voice0
        else:
            w = find(n, at)
            if not w:
                continue
            st = snap_out(n, T(n, w[0]) - 120)
        items.append([st, it])
    items.sort(key=lambda x: x[0])
    inserts = []
    for c in s.cuts:
        cs = s.voice0 + c["src"] + sum(x["gap"] for x in s.cuts if x["src"] < c["src"])
        inserts.append((cs, cs + c["gap"], c))
    first_start = s.gap_start if n not in BLACK_GAP else s.voice0
    bounds = [first_start]
    wins = []
    for (ia, ib, c) in inserts:
        wins.append((bounds[-1], ia))
        bounds.append(ib)
    wins.append((bounds[-1], s.voice_end))
    minlen = int(max(2.6, cfg["cut"] * 0.55) * 1000)
    for wi, (a, b) in enumerate(wins):
        if b - a < 80:
            continue
        its = [[st, it] for st, it in items if a <= st < b] if wi else [[st, it] for st, it in items if st < b]
        its.sort(key=lambda x: x[0])
        if not its or its[0][0] - a > 1500:
            f = filler(n, cfg)
            if f:
                its.insert(0, [a, f])
        else:
            its[0][0] = a
        kept = []
        for st, it in its:
            if kept and st - kept[-1][0] < minlen:
                st = kept[-1][0] + minlen
            if b - st < 1500 and kept:
                continue
            kept.append([st, it])
        for i, (st, it) in enumerate(kept):
            en = kept[i + 1][0] if i + 1 < len(kept) else b
            if en - st < 80:
                continue
            for (pa, pb, pit) in split(n, st, en, it, cfg, fast_t):
                addslot(pa, pb, pit, gr)
    for (cs, ce, c) in inserts:
        if c["kind"] == "bite":
            it = dict(c["item"])
            addslot(cs, ce, dict(it, in_ms=c["in_ms"], play_ms=c["gap"], audio=True, vol=1.0, grade="archive"), gr, fade=10)
            chunk, cc = [], []
            for w in c["words"]:
                if cc and (len(cc) >= 6 or w[1] - cc[-1][2] > 500):
                    chunk.append(cc)
                    cc = []
                cc.append(w)
            if cc:
                chunk.append(cc)
            for ch in chunk:
                txt = " ".join(x[0] for x in ch)
                txt = txt[0].upper() + txt[1:]
                txt = re.sub(r"\bi\b", "I", txt).replace("murfield", "Mirfield")
                ca = cs + (ch[0][1] - c["in_ms"])
                cb = cs + (ch[-1][2] - c["in_ms"]) + 350
                overlays.append(dict(kind="caption", start=int(ca), dur=int(max(900, cb - ca)), text=txt))
        elif c["kind"] == "montage":
            t = cs
            for ref, dur in [("X:9/img-01", 3000), ("X:9/img-07", 3000), ("X:9/img-04", 3000)]:
                sc_, nm = ref.split(":", 1)[1].split("/")
                addslot(t, t + dur, img_item(int(sc_), nm), "golden", fade=18)
                t += dur
            overlays.append(dict(kind="lightleak", start=int(cs - 200), dur=2600))
        elif c["kind"] == "black":
            addslot(cs, ce, dict(type="black", ref="black"), gr, fade=10)
    for t in s.tails:
        if t["kind"] == "bite":
            addslot(t["start"], t["start"] + t["dur"], dict(t["item"], in_ms=t["in_ms"], play_ms=t["dur"], audio=True, vol=1.0, grade="archive"), gr, fade=10)
            txt = " ".join(x[0] for x in t["words"])
            if txt:
                overlays.append(dict(kind="caption", start=int(t["start"] + BITE_LEAD), dur=int(t["len"] + 300), text=re.sub(r"\bi\b", "I", txt[0].upper() + txt[1:])))
        if t["kind"] == "solo":
            overlays.append(dict(kind="solo", start=int(t["start"]), dur=int(t["dur"]), text="Sir Patrick.", flare=True))
    if n in BLACK_GAP:
        addslot(s.gap_start, s.voice0, dict(type="black", ref="black"), gr, fade=12)

# the closing sequence: the Engage clip, then the end card
for t in S[12].tails:
    if t["kind"] == "engage":
        addslot(t["start"], t["start"] + t["dur"], dict(clip_item(12, 3), in_ms=500, play_ms=t["dur"], audio=True, vol=1.0, grade="archive"), "golden", fade=16)
    if t["kind"] == "end":
        addslot(t["start"], t["start"] + t["dur"], dict(type="black", ref="black"), "golden", fade=60)

# each slot runs to the next one's start (footage carries through the breaths and the title cards)
slots.sort(key=lambda x: (x["start"], 1 if x["type"] == "black" else 0))
total = S[12].end
for i, sl in enumerate(slots):
    nxt = next((x["start"] for x in slots[i + 1:] if x["start"] > sl["start"]), total)
    sl["end"] = nxt
slots[-1]["end"] = total

# ------------------------------------------------------------------ overlays
for n in range(1, 13):
    s = S[n]
    cfg = s.cfg
    # chapter card
    if n in TITLED:
        overlays.append(dict(kind="chapter", start=int(s.gap_start), dur=TITLE_MS, text=names[n], solid=(n in BLACK_GAP)))
    for kind, at, dur, off, params in cfg["ov"]:
        t0, t1 = phrase_t(n, at)
        if t0 is None:
            continue
        o = dict(kind=kind, start=int(max(0, t0 + off)), dur=int(dur))
        p = dict(params)
        if kind == "timeline":
            its = []
            for it in p["items"]:
                it = dict(it)
                if it.get("anchor"):
                    a0, _ = phrase_t(n, it["anchor"])
                    it["at"] = int(max(0, (a0 or t0) - o["start"]))
                its.append(it)
            p["items"] = its
        if kind == "awards":
            p["items"] = [dict(it) for it in p["items"]]
        o.update(p)
        overlays.append(o)
    for t in s.tails:
        if t["kind"] == "title":
            overlays.append(dict(kind="videotitle", start=int(t["start"] + 300), dur=int(t["dur"] - 300), line1="Sir Patrick Stewart Has Died at 86", line2="The Life Behind the Captain"))
        if t["kind"] == "hold":
            overlays.append(dict(kind="datehold", start=int(t["start"] - 4200), dur=int(t["dur"] + 4200), l1="Avengers: Doomsday", date="December 18"))
        if t["kind"] == "engage":
            overlays.append(dict(kind="quote", start=int(t["start"] + 500), dur=int(t["dur"] - 500), text="\u201CThank you, Captain. Engage.\u201D", attr="", size=88, gold=True, scrim=0.62))
        if t["kind"] == "end":
            overlays.append(dict(kind="endcard", start=int(t["start"]), dur=int(t["dur"]), channel="SENPAI", sub="Celebrity News"))

# "7 seasons - 178 episodes" etc. need a leading text; Stat renders big number + label
# ------------------------------------------------------------------ chapters (film look)
for n in range(1, 13):
    s = S[n]
    c = s.cfg
    chapters.append(dict(start=int(s.gap_start), end=int(s.end), vignette=c.get("vig", 0.55), grain=c.get("grain", 0.08)))

# ------------------------------------------------------------------ music
BED = {1: "emotional", 2: "emotional", 3: "emotional", 4: "stage", 5: "stage", 6: "heroic", 7: "heroic", 8: "stage",
       9: "stage", 10: "heroic", 11: "emotional", 12: "emotional"}
FILE = {"emotional": "audio/music_emotional.mp3", "heroic": "audio/music_heroic.mp3", "stage": "audio/music_stage.mp3"}
MDUR = {"emotional": 96000, "heroic": 97000, "stage": 211000}
BASE = {"emotional": 0.11, "heroic": 0.15, "stage": 0.15}
NORM = {k: g(v) for k, v in FILE.items()}

# speech activity on the output timeline (for ducking up in the breaths)
speech = []
for v in voice:
    n = int(v["file"][-6:-4])
    a, b = v["src_start"], v["src_end"]
    ws = [w for w in WORDS[n] if a <= w[1] < b]
    for w in ws:
        o0 = v["out_start"] + w[1] - a
        o1 = v["out_start"] + w[2] - a
        if speech and o0 - speech[-1][1] < 450:
            speech[-1][1] = o1
        else:
            speech.append([o0, o1])

runs = []
for n in range(1, 13):
    if n == 5:
        w = find(5, "stewart went anyway")
        cut_t = T(5, pause_after(5, WORDS[5][[x[0] for x in WORDS[5]].index("anyway")][1] if False else w[0] - 300)) if w else S[5].voice0
        cut_t = T(5, snap(5, w[0] - 150)) if w else S[5].voice0
        runs.append(["stage", S[5].gap_start, cut_t])
        runs.append(["heroic", cut_t, S[5].end])
        continue
    runs.append([BED[n], S[n].gap_start if n > 1 else 0, S[n].end])
merged = []
for r in runs:
    if merged and merged[-1][0] == r[0] and abs(merged[-1][2] - r[1]) < 5:
        merged[-1][2] = r[2]
    else:
        merged.append(r)

# events that change the level: ducks under bites, swells, silences
bites = [(c["src"], S[n].voice0, n) for n in S for c in S[n].cuts if c["kind"] == "bite"]
bite_wins = []
for n in S:
    s = S[n]
    for c in s.cuts:
        if c["kind"] == "bite":
            cs = s.voice0 + c["src"] + sum(x["gap"] for x in s.cuts if x["src"] < c["src"])
            bite_wins.append((cs, cs + c["gap"]))
    for t in s.tails:
        if t["kind"] == "bite":
            bite_wins.append((t["start"], t["start"] + t["dur"]))
t_montage = [(S[9].voice0 + c["src"] + sum(x["gap"] for x in S[9].cuts if x["src"] < c["src"]), c["gap"]) for c in S[9].cuts if c["kind"] == "montage"]


def swell(n, phrase, pct, dur_ms, pre=600):
    w = find(n, phrase)
    return (T(n, w[0]) - pre, T(n, w[0]) + dur_ms, pct) if w else None


SWELLS = [x for x in [
    swell(5, "in 1987", 0.45, 9000), swell(10, "december 18th", 0.45, 9000),
    swell(11, "thank goodness for us all", 0.40, 9000), swell(8, "sir patrick", 0.30, 3500),
    swell(9, "that same year", 0.28, 7000),
] if x]
# quiet: first line of scene 2 silent, domestic-violence lines low
quiet = []
w = find(2, "he died on wednesday")
w2 = find(2, "his family announced it the next day")
if w and w2:
    quiet.append((S[2].gap_start, T(2, w2[1]) + 300, 0.0))
v1, v2 = find(3, "he was violent"), find(3, "grew up afraid in his own home")
if v1 and v2:
    quiet.append((T(3, v1[0]) - 400, T(3, v2[1]) + 800, 0.25))


def level(t, bed):
    base = BASE[bed]
    v = base
    # louder in the breaths between speech
    gap = True
    for a, b in speech:
        if a - 150 <= t <= b + 150:
            gap = False
            break
    if gap:
        v = base * 1.9
    for a, b in bite_wins:
        if a - 100 <= t <= b + 100:
            v = base * 0.2
    for a, b, p in SWELLS:
        if a <= t <= b:
            v = p * (1 if True else 1)
    for a, b, f in quiet:
        if a <= t <= b:
            v = base * f
    return v


music = []
cursor_src = {"emotional": 0, "heroic": 0, "stage": 0}
XF = 2000
for bed, a, b in merged:
    t = a
    first = True
    while t < b:
        src = cursor_src[bed] % MDUR[bed]
        room = MDUR[bed] - src
        end = min(b, t + room)
        last_piece = end >= b
        seg_start = t - (XF // 2 if first and a > 0 else 0)
        seg_end = end + (XF // 2 if last_piece and b < total else 0)
        keys = []
        step = 250
        tt = max(0, seg_start)
        while tt <= seg_end + step:
            keys.append([int(tt), round(level(tt, bed) * NORM[bed], 5)])
            tt += step
        # end of film: music up under the end card, 8s fade
        if b >= total:
            end_t = S[12].tails[-1]["start"] if S[12].tails else total
            keys = [k for k in keys if k[0] < end_t] + [[int(end_t), round(0.18 * NORM[bed], 5)], [int(end_t + 1200), round(0.32 * NORM[bed], 5)], [int(total - 7500), round(0.30 * NORM[bed], 5)], [int(total), 0.0]]
        music.append(dict(file=FILE[bed], start=int(max(0, seg_start)), end=int(seg_end), src_off=int(src - (t - seg_start if first and a > 0 else 0)) if src >= (t - seg_start) else 0,
                          fade_in=XF if a > 0 and first else 400, fade_out=XF if (last_piece and b < total) else (8000 if last_piece and b >= total else 1500), keys=keys))
        cursor_src[bed] += end - t
        t = end - 1500 if not last_piece else end
        first = False
        if not last_piece:
            cursor_src[bed] = 0
            first = False

# ------------------------------------------------------------------ sfx (soft; silence on death / violence lines)
sfx = []


def add_sfx(name, start, dur, vol, loop=False, fade=1200):
    f = SFXC[name]["file"]
    sfx.append(dict(file=f, start=int(start), dur=int(dur), fade=fade, volume=vol, loop=loop))


for n in (4, 8, 9):
    add_sfx("theatre", S[n].gap_start, S[n].end - S[n].gap_start, 0.10, loop=True, fade=2500)
add_sfx("starship", S[6].gap_start, S[6].end - S[6].gap_start, 0.10, loop=True, fade=2500)
for t, d in t_montage:
    add_sfx("nyc", t - 300, d + 1500, 0.22, loop=True, fade=1500)
add_sfx("paper", S[3].voice0 + 200, 2500, 0.25)
add_sfx("paper", S[4].voice0 + 400, 2500, 0.22)
for n, ph in ((6, "he was a diplomat"), (6, "the show became four films"), (7, "he played xavier")):
    w = find(n, ph)
    if w:
        add_sfx("whoosh", T(n, w[0]) - 250, 1400, 0.16, fade=300)
w = find(8, "two olivier awards")
if w:
    add_sfx("applause", T(8, w[1]), 4500, 0.20, fade=1500)

props = dict(total_ms=int(total), fps=FPS, slots=slots, chapters=chapters, overlays=overlays, voice=voice, music=music, sfx=sfx)
os.makedirs("renders", exist_ok=True)
json.dump(props, open("renders/stewart.json", "w"), indent=1)
json.dump(dict(scenes={n: dict(start=S[n].gap_start, voice0=S[n].voice0, end=S[n].end) for n in S}, missing=missing), open(f"{OUT}/plan.json", "w"), indent=1)
print(f"total {total/1000:.1f}s ({total/60000:.2f} min), {len(slots)} slots, {len(overlays)} overlays, {len(music)} music pieces")
print("missing anchors:", missing)
for n in S:
    print(n, f"{S[n].gap_start/1000:7.1f} -> {S[n].end/1000:7.1f}")
