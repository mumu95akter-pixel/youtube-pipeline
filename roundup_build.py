"""Build the edit plan for "The Bird, The Bird, and The Bird - Senpai Celebrity News Roundup".

Reads out/roundup.json (scenes timed by voice_sync.py, media from image_search.py / stock_video.py),
out/roundup-words.json (word timings of the joined voice), and writes:

  renders/roundup.json         props for the RoundupVideo composition
  renders/roundup-scenes.json  scenes + sound credits, for credits.py

The voice (v1.mp3 then v2.mp3, joined and levelled into public/audio/roundup_voice.mp3) is never cut:
the voice reads each chapter title aloud, so the title card sits on top of the spoken title.

  - cuts: every cut is snapped to a speech pause found with librosa (target: within 0.25s)
  - grades switch on the first word of a section: bright (default), warm documentary (Dolly Parton),
    cold blue (RJ Mitte, Diddy), cooler (Epstein chapter), serious (what I'm not covering)
  - overlays anchored to spoken words, music keyframes and SFX cues
  - RJ Mitte: no SFX at all and the music drops to near-silence for the death announcement

Usage: python roundup_build.py
"""
import json
import math
import os
import re
import subprocess
import sys

import librosa
import numpy as np
from PIL import Image

import voice_sync

FPS = 30
VOICE = "audio/roundup_voice.mp3"
MUSIC = "audio/music.mp3"
MUSIC2 = "audio/music2.mp3"
SFX_L = "assets/langley/sfx/"
SFX_R = "assets/roundup/sfx/"
TAIL_MS = 5200
TOL_MS = 250
# integrated loudness measured with ffmpeg ebur128 (voice = -18.3 LUFS after loudnorm)
LUFS = {"voice": -18.3, MUSIC: -20.2, MUSIC2: -10.3}

# ch: 0 hook, 1..10 stories, 11 "what I'm not covering", 12 close
# trans = palette of footage transitions (no two cuts in a row ever share one)
CH = {
    0: dict(cut=1.5, min=1.0, grade="bright", trans=["zoom", "flash", "slide", "wipe"], vig=0.62, grain=0.12, fade=5, punch=True),
    1: dict(cut=2.5, min=1.8, grade="bright", trans=["slide", "wipe", "zoom"], vig=0.50, grain=0.10, fade=7),
    2: dict(cut=2.0, min=1.3, grade="bright", trans=["zoom", "flash", "push", "slide"], vig=0.48, grain=0.10, fade=5, punch=True),
    3: dict(cut=3.5, min=2.6, grade="cooler", trans=["blur", "wipe", "fade"], vig=0.55, grain=0.10, fade=12),
    4: dict(cut=3.5, min=2.6, grade="brightwarm", trans=["drop", "slide", "iris"], vig=0.45, grain=0.09, fade=9),
    5: dict(cut=5.5, min=4.0, grade="warmdoc", trans=["fade", "blur"], vig=0.50, grain=0.08, fade=16, gentle=True),
    6: dict(cut=7.0, min=5.0, grade="cold", trans=["fade", "blur"], vig=0.88, grain=0.09, fade=18, gentle=True),
    7: dict(cut=3.5, min=2.6, grade="cold", trans=["wipe", "blur", "fade"], vig=0.62, grain=0.10, fade=10),
    8: dict(cut=2.5, min=1.8, grade="bright", trans=["push", "zoom", "slide"], vig=0.48, grain=0.10, fade=7),
    9: dict(cut=1.8, min=1.2, grade="bright", trans=["flash", "zoom", "wipe", "slide"], vig=0.46, grain=0.10, fade=5, punch=True),
    10: dict(cut=2.5, min=1.8, grade="brightwarm", trans=["iris", "slide", "drop"], vig=0.45, grain=0.09, fade=7),
    11: dict(cut=3.5, min=2.6, grade="serious", trans=["fade", "wipe", "blur"], vig=0.60, grain=0.10, fade=12),
    12: dict(cut=2.5, min=1.8, grade="bright", trans=["zoom", "wipe", "blur"], vig=0.62, grain=0.11, fade=8),
}
MOOD = {1: "gossip", 2: "gossip", 3: "slow", 4: "gossip", 5: "serious", 6: "serious", 7: "serious",
        8: "gossip", 9: "gossip", 10: "gossip", 11: "section"}
CARD_MS = {"gossip": 1900, "slow": 2100, "serious": 2100, "section": 2400}
# the voice says the title aloud; these are the first words of it (as the speech recogniser spells them)
TITLE_SEQ = {
    1: ["kelly", "clarkson", "and", "the"], 2: ["poweraid", "sidney"], 3: ["carol", "radzewill"],
    4: ["mark", "wahlberg", "and", "entourage"], 5: ["dolly", "parton's", "cottage"], 6: ["rj", "mitty"],
    7: ["diddy's", "head", "injury"], 8: ["jay", "z", "and", "fenty"], 9: ["ella", "langley's", "record"],
    10: ["kim", "kardashian", "and", "prince"], 11: ["what", "i'm", "not", "covering"],
}


def tokens(text):
    return voice_sync.tokens(text)


class Plan:
    def __init__(self, data, words, total_voice_ms):
        self.data = data
        self.scenes = data["scenes"]
        self.by_title = {s["title"]: s for s in self.scenes}
        self.words = words
        self.missing = []
        self.voice_end = total_voice_ms
        ch = 0
        for s in self.scenes:
            if s["chapter"] or s["title"] == "Close 1":
                ch += 1
            s["ch"] = ch
        self.n_ch = ch
        self.total = total_voice_ms + TAIL_MS
        self.starts = {0: 0}
        for c in range(1, self.n_ch + 1):
            first = next(s for s in self.scenes if s["ch"] == c)
            if c == 12:
                self.starts[c] = first["start_ms"]
            else:
                self.starts[c] = self._title_start(c, first["start_ms"])

    def _title_start(self, c, scene_start):
        seq = TITLE_SEQ[c]
        lo, hi = scene_start - 9000, scene_start + 400
        w = self.words
        for i in range(len(w) - len(seq) + 1):
            if lo <= w[i][1] <= hi and [x[0] for x in w[i:i + len(seq)]] == seq:
                return int(w[i][1]) - 60
        print(f"  warning: spoken title for chapter {c} not found; using scene start", file=sys.stderr)
        return scene_start - 2500

    def chapter_start(self, c):
        return self.starts[c]

    def chapter_end(self, c):
        return self.starts[c + 1] if c + 1 in self.starts else self.total

    def card_start(self, c):
        return self.starts[c]

    # --- word anchors (script spelling; absolute ms) ---
    def _times(self, title):
        s = self.by_title[title]
        narr = tokens(s["narration"])
        times, j = [None] * len(narr), 0
        for i, tok in enumerate(narr):
            if j < len(s["words"]) and s["words"][j][0] == tok:
                times[i] = s["words"][j][1]
                j += 1
        known = [i for i, t in enumerate(times) if t is not None]
        for i, t in enumerate(times):
            if t is None:
                prev = max((k for k in known if k < i), default=None)
                nxt = min((k for k in known if k > i), default=None)
                if prev is not None and nxt is not None:
                    times[i] = times[prev] + (times[nxt] - times[prev]) * (i - prev) / (nxt - prev)
                elif prev is not None:
                    times[i] = times[prev] + 350 * (i - prev)
                else:
                    times[i] = max(0, times[nxt] - 350 * (nxt - i))
        return narr, times

    def _find(self, title, phrase, nth=0):
        narr, times = self._times(title)
        want = tokens(phrase)
        hits = [i for i in range(len(narr) - len(want) + 1) if narr[i:i + len(want)] == want]
        if len(hits) <= nth:
            self.missing.append((title, phrase, nth))
            return 0, len(want), times
        return hits[nth], len(want), times

    def at(self, title, phrase, nth=0, offset=0):
        i, _, times = self._find(title, phrase, nth)
        return int(self.by_title[title]["start_ms"] + times[i]) + offset

    def end_of(self, title, phrase, nth=0, offset=0):
        i, n, times = self._find(title, phrase, nth)
        last = i + n - 1
        nxt = times[last + 1] if last + 1 < len(times) else times[last] + 350
        return int(self.by_title[title]["start_ms"] + min(nxt, times[last] + 450)) + offset

    def scene_start(self, title):
        return self.by_title[title]["start_ms"]

    def scene_end(self, title):
        return self.by_title[title]["end_ms"]


# ---------------------------------------------------------------- pauses (librosa)
def speech_pauses():
    cache = "out/roundup-pauses.json"
    if os.path.exists(cache):
        return json.load(open(cache))
    y, sr = librosa.load(os.path.join("public", VOICE), sr=22050, mono=True)
    iv = librosa.effects.split(y, top_db=27, frame_length=1024, hop_length=256)
    pts = []
    for (a0, a1), (b0, b1) in zip(iv[:-1], iv[1:]):
        if (b0 - a1) / sr * 1000 >= 55:
            pts.append(int((a1 + b0) / 2 / sr * 1000))
    json.dump(pts, open(cache, "w"))
    return pts


# ---------------------------------------------------------------- media + cuts
def media_for(scene):
    imgs = []
    for im in scene.get("image_files", []):
        try:
            with Image.open(os.path.join("public", im["file"])) as p:
                w, h = p.size
        except Exception:
            continue
        imgs.append({"type": "image", "file": im["file"], "w": w, "h": h})
    clips = [{"type": "video", "file": c["file"], "clipMs": c["end_ms"] - c["start_ms"]} for c in scene.get("clip_files", [])]
    items = []
    for i in range(max(len(imgs), len(clips))):
        if i < len(clips):
            items.append(clips[i])
        if i < len(imgs):
            items.append(imgs[i])
    return items


def build_cuts(plan, pauses):
    P = np.array(sorted(pauses))
    stats = dict(total=0, ok=0, worst=0)

    def nearest(t):
        p = int(P[np.argmin(np.abs(P - t))])
        return p, abs(p - t)

    out = {}
    for ch in range(plan.n_ch + 1):
        cfg = CH[ch]
        c0, c1 = plan.chapter_start(ch), plan.chapter_end(ch)
        scenes = [s for s in plan.scenes if s["ch"] == ch]
        bounds = [c0]
        for s in scenes[1:]:
            p, d = nearest(plan.scene_start(s["title"]))
            if d <= 900 and c0 < p < c1:
                bounds.append(p)
        bounds.append(c1)
        cuts = []
        for a, b in zip(bounds[:-1], bounds[1:]):
            n = max(1, round((b - a) / (cfg["cut"] * 1000)))
            cuts.append(a)
            for k in range(1, n):
                p, d = nearest(a + (b - a) * k / n)
                if d <= 0.42 * cfg["cut"] * 1000 and a < p < b:
                    cuts.append(p)
        cuts = sorted(set(cuts))
        mn = int(cfg["min"] * 1000)
        changed = True
        while changed:
            changed = False
            edges = cuts + [c1]
            for i in range(len(cuts)):
                if edges[i + 1] - edges[i] < mn and i > 0:
                    cuts.pop(i)
                    changed = True
                    break
                if edges[i + 1] - edges[i] < mn and i == 0 and len(cuts) > 1:
                    cuts.pop(1)
                    changed = True
                    break
        out[ch] = (cuts, c0, c1)
        for t in cuts[1:]:
            stats["total"] += 1
            _, d = nearest(t)
            stats["ok"] += d <= TOL_MS
            stats["worst"] = max(stats["worst"], d)
    return out, stats


def assign_media(plan, plan_cuts):
    used = {}
    pools = {ch: [m for s in plan.scenes if s["ch"] == ch for m in media_for(s)] for ch in range(plan.n_ch + 1)}
    allpool = [m for p in pools.values() for m in p]
    blocks, hook_first, prev_file = [], None, None
    last_trans = None
    for ch in range(plan.n_ch + 1):
        cuts, c0, c1 = plan_cuts[ch]
        edges = cuts + [c1]
        pal = CH[ch]["trans"]
        slots = []
        for i, a in enumerate(cuts):
            b = edges[i + 1]
            mid = (a + b) / 2
            cands = [s for s in plan.scenes if s["ch"] == ch and plan.scene_start(s["title"]) - 50 <= mid]
            scene = cands[-1] if cands else next(s for s in plan.scenes if s["ch"] == ch)
            media = media_for(scene) or pools[ch] or allpool
            order = list(media)
            if i == 0:
                order.sort(key=lambda m: m["type"] != "video")
            pick = next((c for c in order if used.get(c["file"], 0) == 0 and c["file"] != prev_file), None)
            if pick is None:
                alt = [c for c in order if c["file"] != prev_file] or order
                pick = min(alt, key=lambda m: used.get(m["file"], 0)) if alt else {"type": "none"}
            if pick["type"] != "none":
                used[pick["file"]] = used.get(pick["file"], 0) + 1
                prev_file = pick["file"]
            slot = dict(pick, start=int(a), end=int(b))
            if ch == 12 and i == 0 and hook_first:
                slot = dict(hook_first, start=int(a), end=int(b))  # the close opens on the hook's first shot
            if ch == 0 and i == 0:
                hook_first = {k: v for k, v in pick.items() if k not in ("start", "end")}
            # transition: cycle this chapter's palette, never the same as the previous cut
            t = pal[i % len(pal)]
            if t == last_trans:
                t = pal[(i + 1) % len(pal)]
            if t == last_trans:
                t = next(x for x in ["slide", "wipe", "zoom", "blur", "fade", "push"] if x != last_trans)
            slot["trans"] = t
            last_trans = t
            slots.append(slot)
        blocks.append(dict(ch=ch, start=c0, end=c1, slots=slots))
    return blocks


# ---------------------------------------------------------------- overlays
def overlays(plan):
    A, E = plan.at, plan.end_of
    o = []

    def add(kind, start, dur, **kw):
        o.append(dict(kind=kind, start=int(max(0, start)), dur=int(max(300, dur)), **kw))

    def rel(t, start):
        return int(t - start)

    # ---------------- chapter cards: only the text after the colon ----------------
    for ch in range(1, 12):
        first = next(s for s in plan.scenes if s["ch"] == ch and s["chapter"])
        title = first["chapter"].rstrip(".")
        add("chapter", plan.card_start(ch), CARD_MS[MOOD[ch]], text=title, mood=MOOD[ch])

    # ---------------- HOOK ----------------
    t = A("Hook 1", "15")
    add("slam", t - 60, 2200, text="$15,000", color="gold", size=380)
    add("bird", A("Hook 1", "mechanical"), 2600)
    add("slam", A("Hook 2", "no sound"), 2400, text="NO AUDIO", color="red", glitch=True, size=330)
    add("scan", plan.scene_start("Hook 2"), plan.scene_end("Hook 2") - plan.scene_start("Hook 2"))
    t = A("Hook 3", "this is senpai")
    add("senpai", t, 2800)
    add("retention", 30000, 2400, text="there are actually three birds")
    for i, (ph, kind) in enumerate([("confirmed means", "confirmed"), ("reported means", "reported"), ("unverified means", "unverified")]):
        add("badge", A("Hook 4", ph), 3000, type=kind, row=i)
    add("bird", A("Hook 5", "first the bird"), 2200)

    # ---------------- 1: Kelly Clarkson and the bird ----------------
    add("location", A("Bird 1", "brooklyn heights"), 3600, text="Brooklyn Heights, NY")
    t = A("Bird 2", "her version")
    sh = A("Bird 3", "the shop's version")
    add("split", t, E("Bird 3", "never for sale") - t + 600, layout="compact", rightAt=rel(sh, t),
        left=dict(label="Her version", text="“Looked her over”", sub="From her own posts"),
        right=dict(label="Shop's version", text="“Never for sale”", sub="Molly is a one-of-a-kind piece"))
    t = A("Bird 5", "three birds")
    add("birds", t - 300, 5200, birds=[
        dict(at=300, price="$15,000", label="Molly, on the wall"), dict(at=1500, price="$2,000", label="The bird offered"),
        dict(at=2700, price="$15,000", label="Her creator's bird")])
    t = A("Bird 7", "tmz obtained")
    add("doc", t, 5600, head="TMZ · security footage", scan=True, tilt=-2, lines=[
        dict(text="TMZ obtained the store's security footage", big=True), dict(text="About five minutes in the shop", dim=True),
        dict(text="Via Pablo Torre · no audio", dim=True)])
    add("scan", plan.scene_start("Bird 7"), plan.scene_end("Bird 8") - plan.scene_start("Bird 7"))
    add("name", A("Bird 9", "adam rubin"), 3200, name="Adam Rubin", role="Co-owner, Art of Play")
    t = A("Bird 9", "and the fight")
    add("timeline", t, 7600, items=[dict(at=300, top="Sat Oct 10", label="In the shop"), dict(at=2600, top="TMZ", label="Footage obtained"),
                                    dict(at=5000, top="The fight", label="Keeps growing", hero=True)])
    t = A("Bird 10", "my read")
    add("quote", t, 3600, text="A camera caught five minutes and no sound.")
    add("stamp", A("Bird 10", "label reported", offset=260), 3000, type="reported", sub="Two accounts · no audio")
    add("retention", 90000, 2400, text="here's the part everyone missed")

    # ---------------- 2: Powerade, Sydney Sweeney, Novig ----------------
    add("name", A("Novig 1", "sydney sweeney"), 3000, name="Sydney Sweeney")
    t = A("Novig 5", "skye nicolson")
    add("name", t, 2800, name="Skye Nicolson", role="Boxing champion")
    add("name", A("Novig 5", "amy hunt"), 2800, name="Amy Hunt", role="Sprinter")
    add("stat", A("Novig 5", "37"), 4600, prefix="", suffix="", from_=0, to=37.5, decimals=1, countS=1.6, unit="MILLION", label="views on X", color="gold")
    t = A("Novig 6", "never just sports")
    add("split", t, 4600, layout="compact", rightAt=1200,
        left=dict(label="Novig ad", text="“Just sports”"), right=dict(label="Powerade's answer", text="“Never just sports”", accent=True))
    ts = A("Novig 6", "times square")
    add("push", ts - 100, 1800, color="rgba(120,190,255,0.9)")
    t = A("Novig 7", "now follow the chain")
    q = A("Novig 9", "the argument is the distribution")
    add("chain", t, q + 5600 - t, steps=[
        dict(at=300, text="Backlash"), dict(at=rel(A("Novig 7", "every athlete"), t), text="Reach"),
        dict(at=rel(A("Novig 7", "powerade rode"), t), text="Powerade"), dict(at=rel(q, t) + 3000, text="Argument = distribution", final=True)])
    add("quote", q, 3200, text="The argument is the distribution.")
    add("badge", A("Novig 9", "the ads are confirmed"), 3200, type="confirmed", sub="ads", row=0)
    add("badge", A("Novig 9", "the business results"), 3200, type="unverified", sub="results", row=1)

    # ---------------- 3: Carole Radziwill ----------------
    add("retention", A("Carole 1", "now i'm slowing"), 2800, text="this is where it gets serious")
    add("name", A("Carole 2", "sai de silva"), 2500, name="Sai De Silva")
    add("name", A("Carole 2", "carole radziwill"), 2500, name="Carole Radziwill")
    add("name", A("Carole 2", "ghislaine maxwell"), 2600, name="Ghislaine Maxwell")
    t = A("Carole 3", "she describes the emails")
    add("doc", t, 6400, head="Released files", scan=True, tilt=1.5, lines=[
        dict(text="Emails · 2004 – 2005", big=True), dict(text="“Casual,” she says", dim=True),
        dict(text="She hasn't been accused of taking part in the crimes (Parade)", dim=True)])
    q = A("Carole 4", "a name showing up")
    add("quote", q, 6200, text="A name showing up in released files doesn't establish wrongdoing.", size=84)
    t = A("Carole 4", "that's the gap")
    add("timeline", t, 6200, items=[dict(at=300, top="Early 2000s", label="Knew Maxwell socially"), dict(at=1500, top="2004 – 05", label="The emails"),
                                    dict(at=2700, top="Tuesday", label="The episode", hero=True)])
    add("badge", A("Carole 5", "label reported", offset=300), 3000, type="reported")

    # ---------------- 4: Mark Wahlberg ----------------
    add("name", A("Wahlberg 1", "mark wahlberg"), 2800, name="Mark Wahlberg")
    add("quote", A("Wahlberg 1", "we might bring it back"), 3200, text="We might bring it back.")
    add("name", A("Wahlberg 2", "ari emanuel"), 2800, name="Ari Emanuel", role="Agent")
    add("name", A("Wahlberg 2", "jeremy piven's"), 2800, name="Jeremy Piven", role="Played Ari Gold")
    t = A("Wahlberg 3", "follow that line")
    add("chain", t, plan.scene_end("Wahlberg 3") - t + 500, steps=[
        dict(at=500, text="Real agent"), dict(at=rel(A("Wahlberg 3", "tv character"), t), text="TV character"),
        dict(at=rel(A("Wahlberg 3", "movie of its own"), t), text="Possible movie", final=True)])
    add("badge", A("Wahlberg 4", "label reported", offset=300), 3000, type="reported")

    # ---------------- 5: Dolly Parton (soft, respectful) ----------------
    add("location", A("Dolly 2", "solvang california"), 3600, text="Solvang, California")
    t = A("Dolly 3", "listed at")
    add("stat", t, 4300, prefix="$", from_=0, to=1995000, countS=2.4, label="listed price", style="gentle", color="white")
    t0 = A("Dolly 3", "she owned")
    add("timeline", t0 - 100, 7200, items=[
        dict(at=100, top="1920", label="House built"), dict(at=rel(A("Dolly 3", "from 2004"), t0), top="2004", label="Dolly buys"),
        dict(at=rel(A("Dolly 3", "to 2014"), t0), top="2014", label="Dolly sells"), dict(at=rel(A("Dolly 3", "to 2014"), t0) + 1400, top="2026", label="Sold", hero=True)])
    add("quote", A("Dolly 5", "fresh flowers and spam"), 3600, text="Fresh flowers, and Spam.", dim=0.6)
    t = A("Dolly 7", "documented ownership")
    add("split", t, E("Dolly 7", "disputed visits") - t + 1400, layout="compact", rightAt=rel(A("Dolly 7", "disputed visits"), t),
        left=dict(label="Documented", text="Ownership", sub="Permits, escrow agent"), right=dict(label="Disputed", text="Visits", sub="Locals disagree"))
    add("badge", A("Dolly 7", "reported by tmz"), 3000, type="reported")

    # ---------------- 6: RJ Mitte (maximum restraint: no SFX, no stat, no split) ----------------
    add("name", A("Mitte 3", "bryan cranston"), 2800, name="Bryan Cranston")
    add("name", A("Mitte 3", "aaron paul"), 2800, name="Aaron Paul")
    add("quiet", A("Mitte 4", "it's on screen now"), 3400, text="Full video on screen now")
    # the 988 line stays on screen ~5s and ends just before the next chapter's card
    l988 = plan.chapter_end(6) - 100 - 5900
    add("line988", l988, 5900)
    add("badge", A("Mitte 2", "his representatives confirmed"), 3800, type="confirmed", quiet=True)

    # ---------------- 7: Diddy ----------------
    t = A("Diddy 1", "around one")
    add("timeline", t - 200, 8200, items=[dict(at=300, top="1 a.m.", label="Ambulance"), dict(at=rel(A("Diddy 1", "back inside"), t - 200), top="Before sunrise", label="Back inside")])
    t = A("Diddy 3", "release date")
    add("timeline", t, 6600, items=[dict(at=300, top="Jan 2028", label="Release date"), dict(at=rel(A("Diddy 3", "march 2028"), t), top="Mar 2028", label="Moved", hero=True)])
    add("stat", A("Diddy 3", "lost 41"), 3600, prefix="", from_=0, to=41, countS=1.2, unit="DAYS", label="good-conduct time lost", color="white", size=240)
    add("doc", A("Diddy 3", "deadline reports"), 6200, head="Sanction · Bureau of Prisons", scan=True, tilt=-1.5, lines=[
        dict(text="−41 days good-conduct time", big=True), dict(text="Per Deadline, citing BOP sources", dim=True),
        dict(text="Reports from sources — not findings in court", dim=True)])
    add("stat", A("Diddy 4", "50 months"), 3400, prefix="", from_=0, to=50, countS=1.2, unit="MONTHS", label="sentence", color="white", size=240)
    add("quote", A("Diddy 4", "don't let anyone"), 4200, text="Don't let anyone merge the injury with the sanctions.", size=84)
    add("badge", A("Diddy 4", "label confirmed", offset=250), 3200, type="confirmed", sub="happened", row=0)
    add("badge", A("Diddy 4", "the cause"), 3200, type="unknown", sub="cause", row=1)

    # ---------------- 8: Jay-Z and Fenty Beauty ----------------
    add("badge", A("Fenty 1", "reported"), 3000, type="reported")
    add("name", A("Fenty 1", "jay z's"), 2200, name="Jay-Z")
    add("stake", A("Fenty 1", "lvmh's"), 4200)
    add("name", A("Fenty 1", "lvmh's"), 2200, name="LVMH", row=1)
    add("name", A("Fenty 1", "rihanna's fenty"), 2400, name="Rihanna")
    add("push", A("Fenty 1", "fenty beauty"), 1500, color="rgba(255,120,190,0.9)")
    t = A("Fenty 3", "marcy venture")
    lab = A("Fenty 4", "label reported")
    add("timeline", t, lab + 2600 - t, items=[
        dict(at=rel(A("Fenty 3", "2019"), t), top="2019", label="Fenty lingerie"), dict(at=rel(A("Fenty 3", "2022"), t), top="2022", label="Investment"),
        dict(at=rel(A("Fenty 3", "2005"), t), top="2005", label="Def Jam"), dict(at=rel(lab, t), top="2026", label="Reported deal", hero=True)])
    add("quote", A("Fenty 4", "it might happen"), 3300, text="It might happen. It hasn't happened.")

    # ---------------- 9: Ella Langley ----------------
    add("badge", A("Ella 1", "confirmed"), 3000, type="confirmed")
    add("name", A("Ella 1", "ella"), 2400, name="Ella Langley")
    t = A("Ella 1", "23")
    add("stat", t - 200, 5600, prefix="", from_=0, to=23, countS=0.9, unit="WEEKS", label="at No. 1 · Hot 100", color="gold", second="24th week", secondAt=rel(A("Ella 1", "24th"), t - 200), size=300)
    add("name", A("Ella 1", "mariah"), 2400, name="Mariah Carey", row=0)
    t = A("Ella 2", "here's why")
    add("weeks", t, A("Ella 3", "it also has") - t + 400)

    # ---------------- 10: Kim Kardashian and Prince Harry ----------------
    add("badge", A("Kim 1", "reported by people"), 3000, type="reported", sub="×2")
    t = A("Kim 1", "kim kardashian")
    add("name", t, 3400, name="Kim K + Lewis Hamilton", pos="top")
    h = A("Kim 2", "prince harry")
    add("split", t, plan.scene_end("Kim 2") - t + 300, layout="compact", rightAt=rel(h, t),
        left=dict(label="Reported · People", text="Getting very serious", sub="Five months after confirming"),
        right=dict(label="Reported · People", text="Skydive for a promise", sub="102-year-old veteran · two foundations"))
    add("name", h, 3200, name="Prince Harry", pos="top")

    # ---------------- what I'm not covering ----------------
    s0 = plan.chapter_start(11)
    add("retention", A("NotCovering 1", "nine headlines"), 3400, text="nine headlines — watch why I skipped each one")
    rows = [
        ("NotCovering 2", "taylor swift", "Swift & Kelce: “catastrophic”", "No details"),
        ("NotCovering 4", "bryce hall", "Bryce Hall: arrest report", "One source only"),
        ("NotCovering 5", "joe manganiello", "Manganiello & Vergara post", "No details"),
        ("NotCovering 5", "britney spears", "Britney Spears vs. her parents", "No details"),
        ("NotCovering 6", "chris brown's", "Chris Brown: child support", "One side's claims"),
        ("NotCovering 6", "selma blair", "Selma Blair: boyfriend's plea", "Involves kids"),
        ("NotCovering 6", "meghan and harry's", "Meghan & Harry's kids at school", "Involves kids"),
        ("NotCovering 7", "luis moncada", "Luis Moncada on RJ Mitte", "Speculation"),
        ("NotCovering 7", "amber siyavus", "Amber Siyavus", "Cause pending"),
    ]
    times = [A(tt, ph) for tt, ph, _, _ in rows]
    lstart = times[0] - 900
    close_start = plan.chapter_start(12)
    sc_start = A("NotCovering 8", "four confirmed") - 700
    add("list", lstart, sc_start - lstart + 400, items=[dict(at=rel(tm, lstart), text=tx, why=wy) for tm, (_, _, tx, wy) in zip(times, rows)])
    add("quote", A("NotCovering 3", "when a headline arrives"), 4800, text="When a headline arrives with no details, I wait.", size=84)
    f, r, n = A("NotCovering 8", "four confirmed"), A("NotCovering 8", "seven reported"), A("NotCovering 8", "nine i left alone")
    add("score", sc_start, close_start - sc_start, cols=[
        dict(n=4, label="Confirmed", color="#22C55E", at=rel(f, sc_start)), dict(n=7, label="Reported", color="#F59E0B", at=rel(r, sc_start)),
        dict(n=9, label="Left alone", color="#EF4444", at=rel(n, sc_start))])

    # ---------------- close (no chapter card): callback to the hook ----------------
    t = A("Close 1", "a camera caught")
    add("bird", A("Close 1", "back to the bird"), 2400)
    qe = t + 9000
    add("quote", t, 9000, text="A camera caught five minutes and no sound. That's the rule: when the receipts don't have audio, don't invent it.", size=72)
    t2 = A("Close 2", "if you want")
    q2 = A("Close 2", "which story")
    add("cards", t2, q2 - t2 + 300, cards=[dict(top="RJ MITTE", text="Full video"), dict(top="DIDDY", text="Full video"),
                                          dict(top="RIHANNA", text="Full video"), dict(top="ELLA", text="Full video")])
    fin = A("Close 2", "this is senpai")
    add("question", q2, fin - q2 - 100, )
    add("senpai", fin, plan.total - fin, final=True)
    return o, dict(quote_close=(t, qe), senpai=fin)


# ---------------------------------------------------------------- audio
def volumedetect(path):
    cache = "out/roundup-levels.json"
    levels = json.load(open(cache)) if os.path.exists(cache) else {}
    if path in levels:
        return levels[path]
    r = subprocess.run(["ffmpeg", "-nostats", "-i", os.path.join("public", path), "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?[\d.]+) dB", r.stderr)
    levels[path] = float(m.group(1)) if m else -25.0
    os.makedirs("out", exist_ok=True)
    json.dump(levels, open(cache, "w"))
    return levels[path]


def music_plan(plan, ov, info):
    A = plan.at
    cs, ce = plan.chapter_start, plan.chapter_end
    g = lambda f: 10 ** ((LUFS["voice"] - LUFS[f]) / 20)   # gain so that 100% == the voice's loudness
    main, alt = [], []

    # hook: builds to 25%, then settles to 15% under the first story
    main += [(0, 0.08), (22000, 0.25), (cs(1) - 600, 0.25), (cs(1) + 1800, 0.15)]
    ts = A("Novig 6", "times square")
    main += [(ts - 1500, 0.15), (ts, 0.45), (ts + 3600, 0.45), (ts + 6000, 0.15)]           # swell on the Times Square reveal
    main += [(cs(3) - 700, 0.15), (cs(3) + 900, 0.10), (ce(3) - 700, 0.10)]                    # serious: duck to 10%
    main += [(cs(4) + 1500, 0.15), (ce(4) - 500, 0.15), (cs(5) + 2400, 0.0)]                   # lighter Wahlberg, then out for Dolly
    # music2 for Dolly (20%), RJ Mitte (8%), Diddy (12%)
    alt += [(cs(5), 0.0), (cs(5) + 2600, 0.20), (ce(5) - 800, 0.20), (cs(6) + 2200, 0.08)]
    d_end = A("Mitte 2", "i won't go beyond that") + 2600
    alt += [(cs(6) + 3500, 0.02), (d_end, 0.02), (d_end + 2500, 0.08), (ce(6) - 600, 0.08), (cs(7) + 2200, 0.12), (ce(7) - 600, 0.12), (cs(8) + 2200, 0.0)]
    main += [(cs(8) - 100, 0.0), (cs(8) + 2200, 0.15)]                                         # back to music.mp3 at 15% for Jay-Z
    t = A("Ella 1", "23")
    main += [(ce(8) - 400, 0.15), (t - 1600, 0.15), (t, 0.45), (t + 3800, 0.45), (t + 6200, 0.15)]  # swell on the record
    main += [(ce(9) - 300, 0.15), (cs(11) - 400, 0.15), (cs(11) + 1200, 0.12), (ce(11) - 600, 0.12)]
    qs, qe = info["quote_close"]
    main += [(qs - 1500, 0.12), (qs + 600, 0.60), (qe, 0.60), (qe + 8000, 0.0), (plan.total, 0.0)]  # swell on the closing quote, 8s fade
    dedup = {}
    for t_, v in sorted(main):
        dedup[int(t_)] = v
    main = sorted(dedup.items())
    dedup = {}
    for t_, v in sorted(alt):
        dedup[int(t_)] = v
    alt = sorted(dedup.items())
    dur = lambda f: int(librosa.get_duration(path=os.path.join("public", f)) * 1000)
    return [dict(file=MUSIC, gain=round(g(MUSIC), 3), duration_ms=dur(MUSIC), keys=[[t_, v] for t_, v in main]),
            dict(file=MUSIC2, gain=round(g(MUSIC2), 3), duration_ms=dur(MUSIC2), keys=[[t_, v] for t_, v in alt])]


SFX_FILES = {
    "whoosh": SFX_L + "whoosh.mp3", "ding": SFX_L + "ding.mp3", "cash": SFX_L + "cash.mp3", "cheer": SFX_L + "cheer.mp3",
    "drone": SFX_L + "drone.wav", "bass": SFX_L + "bass-hit.wav", "room": SFX_L + "room-tone.wav", "cityhum": SFX_L + "city-hum.mp3",
    "pop": SFX_L + "pop.mp3", "applause": SFX_L + "applause.mp3",
    "chirp": SFX_R + "chirp.mp3", "shutter": SFX_R + "shutter.mp3", "paper": SFX_R + "paper.mp3", "xmark": SFX_R + "xmark.mp3",
    "timessquare": SFX_R + "timessquare.mp3", "murmur": SFX_R + "murmur.mp3", "wind": SFX_R + "wind.mp3", "songbirds": SFX_R + "songbirds.mp3",
    "piano": SFX_R + "piano.wav", "glitch": SFX_R + "glitch.mp3", "stamp": SFX_R + "stamp.mp3", "typing": SFX_R + "typing.mp3",
}


def sfx_plan(plan, ov, blocks, info):
    A = plan.at
    cs, ce = plan.chapter_start, plan.chapter_end
    voice_mean = volumedetect(VOICE)
    sf = []
    mitte = (cs(6), ce(6))

    def add(name, start, rel_db, dur=None, loop=False, fade=250):
        f = SFX_FILES[name]
        start = int(max(0, start))
        dur = int(dur or 2500)
        if start < mitte[1] and start + dur > mitte[0]:   # RJ Mitte: complete silence, no SFX at all
            if start >= mitte[0] or start + dur > mitte[1]:
                if start >= mitte[0]:
                    return
                dur = mitte[0] - start - 100
                if dur < 300:
                    return
            else:
                dur = mitte[0] - start - 100
        vol = min(1.0, 10 ** ((voice_mean + rel_db - volumedetect(f)) / 20))   # rel_db below the voice, so never louder than it
        sf.append(dict(file=f, start=start, dur=dur, volume=round(vol, 3), loop=loop, fade=fade))

    # chapter cards: soft whoosh on the gossip/section cards, nothing on the serious ones
    for ch in range(1, 12):
        if MOOD[ch] in ("gossip", "section"):
            add("whoosh", plan.card_start(ch) - 60, -20, 1500, fade=500)
        elif MOOD[ch] == "slow":
            add("whoosh", plan.card_start(ch) - 60, -26, 1500, fade=700)
    # hook
    add("drone", 0, -21, A("Hook 3", "this is senpai") + 600, fade=1200)
    add("chirp", 300, -22, 2200)
    add("chirp", A("Hook 1", "mechanical"), -20, 2400)
    add("shutter", A("Hook 1", "security"), -17, 900)
    add("cash", A("Hook 1", "15"), -17, 2600, fade=300)
    add("bass", A("Hook 1", "15") + 80, -24, 1800, fade=300)
    add("glitch", A("Hook 2", "no sound"), -17, 1400, fade=100)
    add("shutter", A("Hook 2", "shows"), -20, 900)
    add("whoosh", A("Hook 3", "this is senpai") - 150, -21, 1400, fade=300)
    add("chirp", A("Hook 5", "first the bird"), -20, 2400)
    # 1: bird
    add("cash", A("Bird 1", "15"), -19, 2600, fade=300)
    add("chirp", A("Bird 1", "molly"), -21, 2400)
    add("whoosh", A("Bird 2", "her version"), -21, 1200, fade=300)
    add("whoosh", A("Bird 3", "the shop's version"), -21, 1200, fade=300)
    add("cash", A("Bird 4", "15"), -19, 2600, fade=300)
    t = A("Bird 5", "three birds")
    for k, dt in enumerate([0, 1200, 2400]):
        add("chirp", t + dt, -23, 1800)
    add("shutter", A("Bird 7", "tmz obtained"), -20, 900)
    add("murmur", A("Bird 9", "and the fight"), -30, ce(1) - A("Bird 9", "and the fight"), loop=True, fade=3000)
    add("stamp", A("Bird 10", "label reported", offset=260), -17, 1600, fade=200)
    # 2: Novig
    add("cash", A("Novig 5", "37"), -19, 2600, fade=300)
    add("whoosh", A("Novig 6", "never just sports"), -21, 1200, fade=300)
    ts = A("Novig 6", "times square")
    add("timessquare", A("Novig 6", "this week"), -26, ce(2) - A("Novig 6", "this week"), loop=True, fade=1500)
    add("cheer", ts, -20, 3600, fade=900)
    add("whoosh", A("Novig 7", "now follow the chain"), -22, 1200, fade=300)
    # 3: Carole
    add("room", cs(3), -31, ce(3) - cs(3), loop=True, fade=1500)
    add("drone", A("Carole 2", "on tuesday"), -30, 9000, fade=1500)
    add("paper", A("Carole 3", "she describes the emails"), -21, 2600, fade=300)
    # 4: Wahlberg
    add("murmur", cs(4), -31, ce(4) - cs(4), loop=True, fade=1500)
    add("whoosh", A("Wahlberg 3", "follow that line"), -23, 1200, fade=300)
    # 5: Dolly
    add("wind", cs(5), -27, ce(5) - cs(5), loop=True, fade=2000)
    add("songbirds", cs(5), -29, ce(5) - cs(5), loop=True, fade=2000)
    add("piano", A("Dolly 5", "fresh flowers and spam"), -21, 4200, fade=400)
    # 7: Diddy
    add("room", cs(7), -30, ce(7) - cs(7), loop=True, fade=1500)
    add("paper", A("Diddy 3", "deadline reports"), -21, 2600, fade=300)
    # 8: Fenty
    add("cityhum", cs(8), -31, ce(8) - cs(8), loop=True, fade=1500)
    add("cash", A("Fenty 1", "lvmh's"), -20, 3000, fade=400)
    add("cash", A("Fenty 4", "label reported"), -22, 2600, fade=400)
    # 9: Ella
    t = A("Ella 1", "23")
    add("cheer", t, -20, 3400, fade=800)
    add("cash", t + 900, -20, 2600, fade=300)
    add("ding", A("Ella 1", "24th"), -19, 1800)
    add("whoosh", A("Ella 2", "here's why"), -22, 1200, fade=300)
    # 10: Kim + Harry
    add("shutter", A("Kim 1", "kim kardashian"), -19, 900)
    add("shutter", A("Kim 2", "prince harry"), -19, 900)
    add("murmur", cs(10), -31, ce(10) - cs(10), loop=True, fade=1500)
    # not covering: an X sound on every skipped story
    add("room", cs(11), -31, ce(11) - cs(11), loop=True, fade=1500)
    add("paper", A("NotCovering 2", "taylor swift") - 500, -22, 2600, fade=300)
    for ph in [("NotCovering 2", "taylor swift"), ("NotCovering 4", "bryce hall"), ("NotCovering 5", "joe manganiello"), ("NotCovering 5", "britney spears"),
               ("NotCovering 6", "chris brown's"), ("NotCovering 6", "selma blair"), ("NotCovering 6", "meghan and harry's"),
               ("NotCovering 7", "luis moncada"), ("NotCovering 7", "amber siyavus")]:
        add("xmark", A(*ph) + 550, -19, 1500, fade=100)
    for i, ph in enumerate(["four confirmed", "seven reported", "nine i left alone"]):
        add("ding", A("NotCovering 8", ph) + 900, -22, 1800)
    # close: bird chirp callback, soft outro
    add("chirp", A("Close 1", "back to the bird"), -19, 2400)
    add("piano", info["senpai"] + 500, -22, 4200, fade=600)
    add("chirp", info["senpai"] + 1500, -26, 2200)
    # quick whooshes on the fast cuts
    for b in blocks:
        if b["ch"] in (0, 2, 9):
            for s in b["slots"][1:]:
                add("whoosh", s["start"] - 60, -29, 900, fade=250)
    return sf


# ---------------------------------------------------------------- pattern interrupts
def pattern_interrupts(ov, plan, sf_add):
    """If more than 60s pass with no graphic, add a quick flash + whoosh (never in the restrained sections)."""
    graphic = {"slam", "stat", "split", "chain", "quote", "doc", "birds", "list", "stake", "timeline", "cards", "score", "weeks", "chapter", "bird", "senpai",
               "question", "stamp", "push", "flash"}
    ev = sorted([x["start"] for x in ov if x["kind"] in graphic])
    gaps = []
    for a, b in zip(ev[:-1], ev[1:]):
        if b - a > 60000:
            gaps.append((a, b))
    return gaps


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    data = json.load(open("out/roundup.json", encoding="utf-8"))
    words = [tuple(w) for w in json.load(open("out/roundup-words.json"))]
    voice_ms = int(round(librosa.get_duration(path=os.path.join("public", VOICE)) * 1000))
    plan = Plan(data, words, voice_ms)
    pauses = speech_pauses()
    plan_cuts, st = build_cuts(plan, pauses)
    blocks = assign_media(plan, plan_cuts)
    ov, info = overlays(plan)
    if plan.missing:
        print("anchors not found:")
        for m in sorted(set(plan.missing)):
            print("  ", m)
        sys.exit(1)
    for x in ov:
        if "from_" in x:
            x["from"] = x.pop("from_")
    # pattern interrupts where the video goes >60s without a graphic (not in restrained sections)
    gaps = pattern_interrupts(ov, plan, None)
    extra = []
    for a, b in gaps:
        mid = int((a + b) / 2)
        ch = next(c for c in range(plan.n_ch, -1, -1) if plan.chapter_start(c) <= mid)
        if ch not in (5, 6, 7):
            extra.append(dict(kind="flash", start=mid, dur=500))
    ov += extra
    ov.sort(key=lambda x: x["start"])

    sf = sfx_plan(plan, ov, blocks, info)
    for x in extra:
        v = min(1.0, 10 ** ((volumedetect(VOICE) - 21 - volumedetect(SFX_FILES["whoosh"])) / 20))
        sf.append(dict(file=SFX_FILES["whoosh"], start=x["start"] - 40, dur=1200, volume=round(v, 3), loop=False, fade=250))
    total = plan.total
    chapters = []
    for c in range(plan.n_ch + 1):
        cfg = CH[c]
        chapters.append(dict(ch=c, start=plan.chapter_start(c), end=plan.chapter_end(c), grade=cfg["grade"], vignette=cfg["vig"], grain=cfg["grain"],
                             fade=cfg["fade"], punch=bool(cfg.get("punch")), gentle=bool(cfg.get("gentle"))))
    out = dict(
        title=data["title"], channel=data["channel"], fps=FPS, total_ms=total,
        voice=dict(file=VOICE), chapters=chapters, blocks=blocks, overlays=ov, music=music_plan(plan, ov, info), sfx=sf,
    )
    os.makedirs("renders", exist_ok=True)
    json.dump(out, open("renders/roundup.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    # credits: scenes + the Freesound sounds actually used + music
    used = {s["file"] for s in sf}
    cred = {}
    for fn in ("out/langley-sfx.json", "out/roundup-sfx.json"):
        if os.path.exists(fn):
            for v in json.load(open(fn)).values():
                if v["file"] in used:
                    cred[v["file"]] = v
    sc = json.loads(json.dumps(data))
    notes = {"assets/roundup/scene-01/img-06.jpg": "photo has a sponsor/event logo in the background",
             "assets/roundup/scene-11/img-06.jpg": "photo includes the Art of Play logo",
             "assets/roundup/scene-54/img-06.jpg": "identity not confirmed - check it is Ella Langley before publishing",
             "assets/roundup/scene-26/img-05.jpg": "used as a general Real Housewives cast photo"}
    for scene in sc["scenes"]:
        for im in scene.get("image_files", []):
            if im["file"] in notes:
                im["title"] = f"{im['title']} [{notes[im['file']]}]"
    sc["sfx"] = {"used": list(cred.values())}
    sc["music"] = {"title": "music.mp3 and music2.mp3 - supplied by the channel (track titles not recorded)"}
    json.dump(sc, open("renders/roundup-scenes.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    # ---- report / quality gates ----
    print(f"total {total/1000:.1f}s ({total*FPS//1000} frames); {sum(len(b['slots']) for b in blocks)} cuts; {len(ov)} overlays; {len(sf)} sfx")
    print(f"cuts within {TOL_MS}ms of a speech pause: {st['ok']}/{st['total']} (worst {st['worst']}ms)")
    flat = [s for b in blocks for s in b["slots"]]
    dup = sum(1 for a, b in zip(flat[:-1], flat[1:]) if a["trans"] == b["trans"])
    print(f"consecutive cuts sharing a transition: {dup}")
    print(f"slots without media: {sum(1 for s in flat if s['type'] == 'none')}; slots shorter than 3s: {sum(1 for s in flat if s['end'] - s['start'] < 3000)}")
    for c in chapters:
        n = [s for b in blocks if b["ch"] == c["ch"] for s in b["slots"]]
        durs = [(s["end"] - s["start"]) / 1000 for s in n]
        print(f'  ch{c["ch"]:2d} {c["start"]/1000:6.1f}-{c["end"]/1000:6.1f}s {c["grade"]:10s} cuts={len(n):3d} min={min(durs):.1f}s avg={sum(durs)/len(durs):.1f}s unique={len({s["file"] for s in n if s["type"]!="none"}):2d}')
    ev = sorted(x["start"] for x in ov if x["kind"] not in ("scan", "retention", "badge", "name", "location", "line988", "quiet"))
    print(f"longest stretch without a graphic: {max(b - a for a, b in zip(ev[:-1], ev[1:]))/1000:.1f}s; interrupts added: {len(extra)}")
    mitte_sfx = [s for s in sf if s["start"] < plan.chapter_end(6) and s["start"] + s["dur"] > plan.chapter_start(6)]
    print(f"SFX inside RJ Mitte section: {len(mitte_sfx)}")
    for x in ov:
        print(f'  {x["start"]/1000:7.1f}s +{x["dur"]/1000:4.1f}  {x["kind"]:9s} {x.get("text") or x.get("name") or x.get("head") or x.get("type") or ""}')


if __name__ == "__main__":
    main()
