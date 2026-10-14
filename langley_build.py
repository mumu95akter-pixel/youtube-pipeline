"""Build the edit plan for "She Beat Mariah Carey's Record": renders/langley.json

Reads out/langley.json (scenes timed by mitte_timing.py, media from image_search.py /
stock_video.py) and produces the props for the LangleyVideo composition:

  - voice segments: the voiceover is cut at pauses; silence is inserted for chapter cards and
    the deliberate retention pauses (open loops, near-silence, black beat)
  - cuts: every cut is snapped to a speech pause found with librosa (target: within 0.25s)
  - overlays: chapter cards (text after the colon only), stats that count up, maps, split
    screens, quote cards, name labels, retention text, VFX
  - music keyframes (music2 for the hook, music.mp3 after) and SFX cues

Usage: python langley_build.py [--check]
"""
import json
import os
import sys

import librosa
import numpy as np
from PIL import Image

import voice_sync

FPS = 30
VOICE = "audio/langley-voice.mp3"
MUSIC = "audio/langley-music.mp3"
MUSIC2 = "audio/langley-music2.mp3"
SFXD = "assets/langley/sfx/"
GAP_MS = 1900          # chapter title card (on screen ~1.9s: fade in, hold, fade out)
FLASH_MS = 600         # "23" flash before chapter 1
NEAR_SILENCE_MS = 3000 # pattern interrupt before the chapter nearest the 2:00 mark
BLACK_MS = 1000        # full-screen black before the fastest section
GUESS_MS = 2000        # open loop in "The song"
TEASE_MS = 1000        # silence after the "might stand" tease in chapter 5
LAND_MS = 1700         # silence after "...in a row." so the final quote card can land
TAIL_MS = 3600         # hold after the last word: SENPAI + particle burst
TOL_MS = 250           # every cut must sit within this of a speech pause

# cut = target seconds per cut, min = shortest allowed cut, trans = this chapter's transition style
CHAPTERS = {
    0: dict(cut=2.0, min=1.6, trans="zoom", vignette=0.62, grain=0.11, fade=6),     # hook: dramatic reveal -> MrBeast
    1: dict(cut=3.0, min=2.4, trans="slide", vignette=0.50, grain=0.09, fade=7),    # Vox + Veritasium
    2: dict(cut=4.5, min=3.2, trans="fade", vignette=0.50, grain=0.08, fade=12),    # documentary
    3: dict(cut=3.0, min=2.4, trans="wipe", vignette=0.55, grain=0.10, fade=9),     # Vice / Insider
    4: dict(cut=4.5, min=3.2, trans="blur", vignette=0.52, grain=0.09, fade=12),    # documentary
    5: dict(cut=3.5, min=2.8, trans="push", vignette=0.50, grain=0.08, fade=9),     # Veritasium
    6: dict(cut=2.0, min=1.6, trans="flash", vignette=0.48, grain=0.10, fade=5),    # Vox rapid fire
    7: dict(cut=3.5, min=2.8, trans="iris", vignette=0.52, grain=0.09, fade=10),    # Vice, direct to viewer
    8: dict(cut=5.5, min=3.6, trans="fade", vignette=0.55, grain=0.08, fade=16),    # cinematic
    9: dict(cut=3.5, min=2.8, trans="zoom", vignette=0.60, grain=0.10, fade=9),     # close: cinematic + MrBeast finale
}
NO_CARD = {9}  # "The close" has no title card


def tokens(text):
    return voice_sync.tokens(text)


class Plan:
    def __init__(self, data, words):
        self.data = data
        self.scenes = data["scenes"]
        self.by_title = {s["title"]: s for s in self.scenes}
        ch = 0
        for s in self.scenes:
            if s["chapter"] or s["title"] == "Close 1":
                ch += 1
            s["ch"] = ch
        self.n_chapters = ch
        self.words = words
        self.voice_end = int(round(librosa.get_duration(path=os.path.join("public", VOICE)) * 1000))
        self.breaks = self._breaks()
        # pauses: (src_ms, gap_ms). "pre" = silence/black/flash before the card inside the gap
        self.pre = {}
        self.pauses = []
        near = self._near_two_minutes()
        for c, b in self.breaks.items():
            pre = {1: FLASH_MS, near: NEAR_SILENCE_MS, 6: BLACK_MS}.get(c, 0)
            self.pre[c] = pre
            self.pauses.append((b, GAP_MS + pre))
        self.guess_b = self._between("Song 1", "Song 2")
        self.tease_b = self._between("Harder 1", "Harder 2")
        self.land_b = self._between("Close 2", "Close 3")
        self.pauses += [(self.guess_b, GUESS_MS), (self.tease_b, TEASE_MS), (self.land_b, LAND_MS)]
        self.pauses.sort()
        self.near_ch = near

    def _between(self, a, b):
        sa, sb = self.by_title[a], self.by_title[b]
        end_a = max((w[2] for w in self.words if w[2] <= sb["start_ms"] + 200 and w[1] < sb["start_ms"] + 200 and w[1] >= sa["start_ms"]), default=sb["start_ms"] - 300)
        first_b = min((w[1] for w in self.words if w[1] >= sb["start_ms"] - 100), default=sb["start_ms"])
        return int((end_a + first_b) / 2) if first_b - end_a >= 150 else int(first_b - 100)

    def _breaks(self):
        out = {}
        for ch in range(1, self.n_chapters + 1):
            if ch in NO_CARD:
                continue
            first = next(s for s in self.scenes if s["ch"] == ch and s["chapter"])
            out[ch] = self._between_start(first["start_ms"])
        return out

    def _between_start(self, start):
        prev_end = max((w[2] for w in self.words if w[2] <= start + 200 and w[1] < start), default=start - 400)
        first_word = min((w[1] for w in self.words if w[1] >= start - 100), default=start)
        gap = first_word - prev_end
        return int(prev_end + gap / 2) if gap >= 250 else int(first_word - 120)

    def _near_two_minutes(self):
        """The chapter break whose output time is closest to 2:00 gets the 3s near-silence."""
        best, best_d = None, 1e12
        shift = 0
        for ch in sorted(self.breaks):
            b = self.breaks[ch]
            gap = GAP_MS + {1: FLASH_MS}.get(ch, 0)
            t = b + shift
            if ch not in (1, 6) and abs(t - 120000) < best_d:
                best, best_d = ch, abs(t - 120000)
            shift += gap
        return best

    # --- source (voice) time -> output time ---
    def T(self, src_ms):
        return int(src_ms + sum(g for b, g in self.pauses if b <= src_ms))

    def card_start(self, ch):
        b = self.breaks[ch]
        return b + sum(g for p, g in self.pauses if p < b) + self.pre[ch]

    def break_out(self, ch):
        """Output time the break (silence/black/flash) begins."""
        b = self.breaks[ch]
        return b + sum(g for p, g in self.pauses if p < b)

    def chapter_start(self, ch):
        if ch in self.breaks:
            return self.card_start(ch)
        first = next(s for s in self.scenes if s["ch"] == ch)
        return self.T(first["start_ms"])

    def chapter_end(self, ch):
        nxt = [s for s in self.scenes if s["ch"] == ch + 1]
        if not nxt:
            return self.total
        return self.break_out(ch + 1) if ch + 1 == 6 else self.chapter_start(ch + 1)

    @property
    def total(self):
        return self.T(self.voice_end) + TAIL_MS

    # --- word anchors ---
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
            raise SystemExit(f"anchor not found: {title!r} / {phrase!r} (nth={nth})")
        return hits[nth], len(want), times

    def at(self, title, phrase, nth=0, offset=0):
        i, _, times = self._find(title, phrase, nth)
        return self.T(self.by_title[title]["start_ms"] + int(times[i])) + offset

    def word_times(self, title, phrase, nth=0):
        """Output time of every word in `phrase` (for word-by-word quote cards)."""
        i, n, times = self._find(title, phrase, nth)
        base = self.by_title[title]["start_ms"]
        return [self.T(base + int(times[k])) for k in range(i, i + n)]

    def scene_start(self, title):
        return self.T(self.by_title[title]["start_ms"])

    def scene_end(self, title):
        return self.T(self.by_title[title]["end_ms"] - 1) + 1


# ---------------------------------------------------------------- pauses (librosa)
def speech_pauses(plan):
    """Midpoints (source ms) of silences >= 90ms in the voiceover, found with librosa."""
    cache = "out/langley-pauses.json"
    if os.path.exists(cache):
        return json.load(open(cache))
    y, sr = librosa.load(os.path.join("public", VOICE), sr=22050, mono=True)
    iv = librosa.effects.split(y, top_db=27, frame_length=1024, hop_length=256)
    pts = []
    for (a0, a1), (b0, b1) in zip(iv[:-1], iv[1:]):
        gap_ms = (b0 - a1) / sr * 1000
        if gap_ms >= 55:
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
        imgs.append({"type": "image", "file": im["file"], "w": w, "h": h, "query": im.get("query"), "source": im.get("source_page")})
    clips = [{"type": "video", "file": c["file"], "clipMs": c["end_ms"] - c["start_ms"], "query": c.get("query")}
             for c in scene.get("clip_files", [])]
    items = []
    for i in range(max(len(imgs), len(clips))):
        if i < len(clips):
            items.append(clips[i])
        if i < len(imgs):
            items.append(imgs[i])
    return items


def build_cuts(plan, pauses_out):
    """Return [(ch, [cut start times...], chapter_start, chapter_end)] with every cut on a pause."""
    P = np.array(sorted(pauses_out))
    stats = dict(total=0, ok=0, worst=0)

    def nearest(t):
        if not len(P):
            return t, 1e9
        p = int(P[np.argmin(np.abs(P - t))])
        return p, abs(p - t)

    plan_cuts = {}
    for ch in range(plan.n_chapters + 1):
        cfg = CHAPTERS[ch]
        c0, c1 = plan.chapter_start(ch), plan.chapter_end(ch)
        scenes = [s for s in plan.scenes if s["ch"] == ch]
        bounds = [c0]
        for s in scenes[1:]:
            t = plan.scene_start(s["title"])
            p, d = nearest(t)
            if d <= 900:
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
        # enforce the minimum hold: drop the cut that follows a too-short segment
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
        plan_cuts[ch] = (cuts, c0, c1)
        for t in cuts[1:]:
            stats["total"] += 1
            _, d = nearest(t)
            stats["ok"] += d <= TOL_MS
            stats["worst"] = max(stats["worst"], d)
    return plan_cuts, stats


def assign_media(plan, plan_cuts):
    used = {}
    pools = {ch: [m for s in plan.scenes if s["ch"] == ch for m in media_for(s)] for ch in range(plan.n_chapters + 1)}
    allpool = [m for p in pools.values() for m in p]
    blocks = []
    hook_first = None
    for ch in range(plan.n_chapters + 1):
        cuts, c0, c1 = plan_cuts[ch]
        edges = cuts + [c1]
        slots = []
        for i, a in enumerate(cuts):
            b = edges[i + 1]
            mid = (a + b) / 2
            scene = next((s for s in plan.scenes if s["ch"] == ch and plan.scene_start(s["title"]) - 50 <= mid), None)
            cands = [s for s in plan.scenes if s["ch"] == ch and plan.scene_start(s["title"]) - 50 <= mid]
            scene = cands[-1] if cands else next(s for s in plan.scenes if s["ch"] == ch)
            media = media_for(scene) or pools[ch] or allpool
            pick = None
            order = list(media)
            if i == 0:  # chapters open on moving footage when there is some
                order.sort(key=lambda m: m["type"] != "video")
            for cand in order:
                if used.get(cand["file"], 0) == 0:
                    pick = cand
                    break
            if pick is None:
                pick = min(order, key=lambda m: used.get(m["file"], 0)) if order else {"type": "none"}
            if pick["type"] != "none":
                used[pick["file"]] = used.get(pick["file"], 0) + 1
            slot = dict(pick, start=int(a), end=int(b))
            if ch == 9 and i == 0 and hook_first:
                slot = dict(hook_first, start=int(a), end=int(b))   # close opens on the exact opening shot
            if ch == 0 and i == 0:
                hook_first = {k: v for k, v in pick.items() if k not in ("start", "end")}
            slots.append(slot)
        blocks.append(dict(ch=ch, start=c0, end=c1, slots=slots))
    return blocks


# ---------------------------------------------------------------- overlays
def overlays(plan):
    A, W = plan.at, plan.word_times
    o = []

    def add(kind, start, dur, **kw):
        o.append(dict(kind=kind, start=int(start), dur=int(max(300, dur)), **kw))

    # ---- chapter cards: only the text after the colon ----
    for ch in plan.breaks:
        first = next(s for s in plan.scenes if s["ch"] == ch and s["chapter"])
        add("chapter", plan.card_start(ch), GAP_MS, text=first["chapter"].strip())

    # ---- HOOK: dramatic reveal -> MrBeast ----
    add("slam", A("Hook 1", "seven", offset=-150), 2800, text="7 YEARS", scrim=0.55)
    add("goldnum", A("Hook 1", "no one"), 2400, text="No. 1", y=-40)
    add("name", A("Hook 2", "it") - 100, 3300, name="Mariah Carey", role="All I Want for Christmas Is You")
    add("slam", A("Hook 2", "nobody") - 200, 2400, text="22 WEEKS", size=260, scrim=0.6)   # cut away before Ella's number
    reveal_t = A("Hook 3", "then") - 120
    add("leak", reveal_t - 250, 1000, strength=0.95)
    add("slam", reveal_t + 150, 2900, text="27 YEARS OLD", size=210, color="gold", scrim=0.5, sub="Ella Langley")
    add("name", A("Hook 3", "alabama"), 3300, name="Ella Langley", role="country artist")
    add("flash", plan.break_out(1), 500, text="23")      # flashed for half a second, then cut away

    # ---- CH1: the record, in one breath (Vox + Veritasium) ----
    cs1 = plan.card_start(1) + GAP_MS
    L = A("Record 1", "23")
    S = max(L - 2900, cs1 + 100)
    steps = [S + 0, S + 650, S + 1250, S + 1800]
    steps = [min(x, L - 700 + 150 * i) for i, x in enumerate(steps)]
    vals = [19, 20, 21, 22]
    add("count", S, A("Record 1", "68") - S - 200,
        steps=[dict(at=t - S, v=v) for t, v in zip(steps, vals)] + [dict(at=L - S, v=23)], label="WEEKS")
    add("stat", A("Record 1", "68") - 100, 3400, text="68-YEAR", sub="history of the chart", big=150)
    mt = A("Record 2", "the old")
    add("split", mt, A("Record 2", "one report") - mt + 300, left=dict(label="Mariah Carey", num="22", unit="weeks"),
        right=dict(label="Ella Langley", num="23", unit="weeks", gold=True), rightAt=1700, push=True)
    t24 = A("Record 3", "24th")
    add("count", A("Record 3", "and") - 100, plan.scene_end("Record 3") - A("Record 3", "and") + 400, steps=[dict(at=0, v=23)], label="WEEKS",
        second=dict(v=24, at=t24 - (A("Record 3", "and") - 100)))
    r4 = A("Record 4", "before") - 100
    t_old, t_bar, t_ella = A("Record 4", "old"), A("Record 4", "bar"), A("Record 4", "ella")
    add("timeline", r4, plan.scene_end("Record 4") - r4 - 100,
        items=[dict(top="19 WKS", label="Old Town Road", at=t_old - r4), dict(top="19 WKS", label="A Bar Song (Tipsy)", at=t_bar - r4),
               dict(top="23 WKS", label="Choosin' Texas", at=t_ella - r4, hero=True)])
    add("name", A("Record 4", "lil"), 3200, name="Lil Nas X", pos="top")
    add("name", A("Record 4", "shaboozey's"), 3200, name="Shaboozey", pos="top")

    # ---- CH2: where she's from (documentary) ----
    add("location", A("Where 1", "alabama"), 3300, text="Alabama")
    add("location", A("Where 1", "nashville"), 3600, text="Nashville, Tennessee")
    add("name", A("Where 2", "riley"), 3400, name="Riley Green", role="country artist")
    add("album", A("Where 2", "hungover") - 200, 3600, title="Hungover", caption="THE EARLIER ALBUM", rot=-3)
    add("album", A("Where 3", "dandelion"), 4600, title="Dandelion", caption="THE SECOND ALBUM", rot=2.5)

    # ---- CH3: the song (Vice / Insider) ----
    g0 = plan.guess_b + sum(g for b, g in plan.pauses if b < plan.guess_b)
    add("guess", g0, GUESS_MS, text="Which two states?")
    s2 = A("Song 2", "tennessee") - 400
    tn, tx = A("Song 2", "tennessee"), A("Song 2", "texas")
    add("usmap", s2, plan.scene_end("Song 2") - s2, tnAt=tn - s2, txAt=tx - s2)
    add("location", tn, plan.scene_end("Song 2") - tn - 300, text="Tennessee")
    add("location", tx, plan.scene_end("Song 2") - tx - 300, text="Texas", row=1, red=True)
    q_words = W("Song 3", "the triangle isn't two women and a man it's two places and a man")
    q0 = q_words[0] - 150
    def qd(wt, hold, start=None, limit=None):
        d = int((wt[-1] - wt[0]) + 450 + hold + 700 + 300)
        return min(d, limit - start) if limit else d
    add("quote", q0, qd(q_words, 900, q0, A("Song 3", "tennessee") - 100), text="The triangle isn't two women and a man.\nIt's two places and a man.", size=74,
        wordAt=[w - q0 for w in q_words], revealMs=q_words[-1] - q0, swell=True)
    ts = A("Song 3", "tennessee")
    add("leak", ts - 450, 1000, strength=0.8)
    add("statesplit", ts - 200, plan.scene_end("Song 3") - ts + 200)

    # ---- CH4: Miranda Lambert (documentary) ----
    add("name", A("Miranda 1", "miranda"), 4300, name="Miranda Lambert", role="country artist + co-writer", row=0)
    add("name", A("Miranda 1", "luke"), 3600, name="Luke Dick", role="songwriter", row=1)
    add("name", A("Miranda 1", "joybeth"), 3300, name="Joybeth Taylor", role="songwriter", row=2)
    add("name", A("Miranda 1", "ben"), 3300, name="Ben West", role="producer", row=0)
    add("scan", plan.chapter_start(4) + GAP_MS, 2400)
    mq = W("Miranda 3", "songs like this don't happen by luck")
    mq0 = mq[0] - 150
    add("quote", mq0, qd(mq, 900), text="Songs like this don't happen by luck.", size=88, wordAt=[w - mq0 for w in mq], revealMs=mq[-1] - mq0)

    # ---- CH5: why the record is harder than it looks (Veritasium) ----
    tz = plan.tease_b + sum(g for b, g in plan.pauses if b < plan.tease_b)
    add("guess", tz, TEASE_MS, text="Here's why this record might never be broken", noq=True)
    h2 = A("Harder 2", "mariah's") - 200
    wk, t20 = A("Harder 3", "week"), A("Harder 3", "20")
    rate = (t20 - wk) / 20.0
    add("weeksplit", h2, plan.scene_end("Harder 3") - h2 - 100, runAt=wk - h2, runS=rate * 24, hiAt=t20 - h2)
    add("stat", t20 - 150, 3600, text="20 STRAIGHT WEEKS", sub="no December to lean on", big=110, highlight=True)
    hq = W("Harder 4", "mariah's is a song people pull out every winter ella's is a song people wouldn't put down for half a year")
    hq0 = hq[0] - 150
    add("quote", hq0, qd(hq, 900, hq0, plan.chapter_end(5) - 50), text="Mariah's is a song people pull out every winter.\nElla's is a song people wouldn't put down for half a year.",
        size=64, wordAt=[w - hq0 for w in hq], revealMs=hq[-1] - hq0, swell=True)

    # ---- CH6: everything else it did (Vox rapid fire) ----
    def rapid(title, phrase, **kw):
        add("rapid", A(title, phrase) - 150, 2250, **kw)
    rapid("Else 2", "41", to=41, suffix=" WEEKS", label="Hot Country Songs")
    rapid("Else 2", "34", to=34, suffix=" WEEKS", label="Country Streaming")
    rapid("Else 2", "23", to=23, suffix=" WEEKS", label="Streaming Songs")
    rapid("Else 2", "18", to=18, suffix=" WEEKS", label="Country Airplay")
    add("rapid", A("Else 3", "712") - 200, 3000, to=712, roll=True, suffix="MILLION", label="Spotify plays", size=330, countS=1.0)
    add("rapid", A("Else 4", "no one") - 150, 2400, text="No. 1", label="UK Singles Chart", size=340, countS=0.6)
    w0 = A("Else 4", "it hit") - 300
    uk_t, ca_t, au_t, nl_t = w0 + 200, A("Else 4", "canada"), A("Else 4", "australia"), A("Else 4", "netherlands")
    add("worldmap", w0, plan.scene_end("Else 4") - w0 + 300,
        order=[dict(key="UK", at=uk_t - w0, label="UK", dx=-24, anchor="end"), dict(key="Canada", at=ca_t - w0), dict(key="Australia", at=au_t - w0, dx=-26, anchor="end"), dict(key="Netherlands", at=nl_t - w0, label="Netherlands", dx=26)])
    add("rapid", A("Else 5", "seven") - 150, 2400, to=7, suffix=" TROPHIES", label="ACM Awards 2026", size=340, countS=0.8)
    add("trophy", A("Else 5", "the most") - 100, 3300, num="7", caption="MOST EVER IN A SINGLE YEAR")
    add("name", A("Else 5", "female"), 3400, name="ACM Female Artist of the Year")
    add("push", A("Else 5", "female"), 1200, strength=0.9)
    add("name", A("Else 5", "american", nth=0), 3200, name="2 American Music Awards", role="best female country artist · best country song", row=0)

    # ---- CH7: why did this one hit (Vice / Insider) ----
    y0 = A("Why 2", "first") - 200
    pt = [A("Why 2", "first"), A("Why 3", "second"), A("Why 4", "third")]
    add("points", y0, plan.scene_end("Why 4") - y0 - 150, points=[
        dict(text="Easy to explain in one sentence", at=pt[0] - y0),
        dict(text="Tennessee vs Texas — pick a side", at=pt[1] - y0),
        dict(text="Country crossover door already open", at=pt[2] - y0)])
    for t in pt:
        add("leak", t - 450, 900, strength=0.7)
    add("name", A("Why 4", "shaboozey"), 3000, name="Shaboozey", pos="top")

    # ---- CH8: is she done (cinematic) ----
    t_cma, t_gr, t_tour = A("Done 3", "cmas"), A("Done 3", "grammys"), A("Done 3", "tour")
    tl0 = t_cma - 350
    add("timeline", tl0, t_tour - tl0 + 3000, items=[dict(top="CMAs", label="coming up", at=t_cma - tl0), dict(top="Grammys", label="on the horizon", at=t_gr - tl0),
                                                       dict(top="Tour", label="still running", at=t_tour - tl0, hero=True)])
    dq = W("Done 3", "she's an artist who got a song big enough to match the work she'd already done")
    dq0 = dq[0] - 150
    add("quote", dq0, qd(dq, 900, dq0, plan.chapter_start(9) + 250), text="She's an artist who got a song big enough\nto match the work she'd already done.", size=70, wordAt=[w - dq0 for w in dq], revealMs=dq[-1] - dq0, swell=True)

    # ---- CLOSE: cinematic + MrBeast finale ----
    c0 = plan.chapter_start(9)
    add("slam", c0 + 150, 2900, text="24 WEEKS", color="gold", scrim=0.5)                 # same animation as "7 YEARS"
    q_start = A("Close 2", "it") - 150
    ends = [x for x in o if x["kind"] == "quote"]
    max_hold = max(x["dur"] - 450 - x["revealMs"] - 700 for x in ends) if ends else 900
    hold = max(max_hold + 1000, 2200)
    span = 4000
    final_dur = 450 + span + hold + 700
    plan.final_quote = (q_start, final_dur)
    add("quote", q_start, final_dur, text="It beat Mariah Carey.\nIt beat a record that stood for seven years.\nAnd it did it in a row.", size=80, revealMs=span, swell=True, dim=0.78)
    ns = A("Close 3", "ranked") - 300
    add("nextcard", ns, plan.scene_end("Close 3") - ns + 500, text="The songs that held No. 1 the longest, ranked")
    fin = A("Close 4", "this") - 300
    end = plan.total
    add("finale", fin, end - fin, channel="SENPAI")

    # ---- pattern interrupts + retention hooks ----
    add("black", plan.break_out(6), BLACK_MS)                                 # 1s of black, then a hard cut into the fastest section
    for t_s, txt in [(28.8, "but here's the part nobody talks about"), (60.0, "this is where it gets interesting"),
                     (120.0, "wait for the Miranda Lambert detail"), (210.0, "the record comparison most people get wrong")]:
        add("retention", int(t_s * 1000), 1500, text=txt)
    return o


# ---------------------------------------------------------------- music + sfx
def music_plan(plan, ov):
    end = plan.total
    c1 = plan.card_start(1)
    L = plan.at("Record 1", "23")
    hook = [(0, 0.0), (1200, 0.25), (plan.break_out(1) + 300, 0.25), (c1 + 700, 0.0)]           # tension builder, 25%
    main = [(plan.break_out(1) + 300, 0.0), (c1 + GAP_MS - 200, 0.15)]                         # crossfade at Title 1
    def swell(centre, peak, up, hold, down, base=0.15):
        main.extend([(centre - up, base), (centre, peak), (centre + hold, peak), (centre + hold + down, base)])
    swell(L, 0.50, 1800, 1700, 2200)                                                            # "23 WEEKS" reveal
    qs = [x for x in ov if x["kind"] == "quote"]
    q_song, q_mir, q_harder, q_done, q_close = qs[0], qs[1], qs[2], qs[3], qs[4]
    swell(q_song["start"] + 600, 0.40, 1400, 2400, 2200)
    # near-silence before the chapter nearest 2:00
    nb = plan.break_out(plan.near_ch)
    main.extend([(nb - 700, 0.15), (nb + 300, 0.02), (nb + NEAR_SILENCE_MS - 200, 0.02), (nb + NEAR_SILENCE_MS + GAP_MS, 0.15)])
    swell(q_harder["start"] + 700, 0.45, 1800, 3400, 2400)
    # black beat, then the most energetic music of the video through "Everything else it did"
    b6 = plan.break_out(6)
    main.extend([(b6 - 600, 0.15), (b6 + 100, 0.0), (b6 + BLACK_MS + 200, 0.0), (b6 + BLACK_MS + GAP_MS + 500, 0.60),
                 (plan.chapter_end(6) - 900, 0.60), (plan.chapter_end(6) + 1200, 0.15)])
    swell(q_done["start"] + 600, 0.40, 1400, 2400, 2200)
    # finale: 70% on the final quote card, back up for the SENPAI hold, then a short fade
    cq = q_close["start"] + 500
    main.extend([(cq - 1800, 0.15), (cq, 0.70), (cq + 5200, 0.70), (cq + 7600, 0.42), (end - 4200, 0.45), (end - 3000, 0.70), (end - 1000, 0.70), (end, 0.0)])
    dedup = {}
    for t, v in sorted(main):
        dedup[int(t)] = v
    main = sorted(dedup.items())
    dur = lambda f: int(librosa.get_duration(path=os.path.join("public", f)) * 1000)
    return [dict(file=MUSIC2, gain=1.0, duration_ms=dur(MUSIC2), keys=[[t, v] for t, v in hook]),
            dict(file=MUSIC, gain=1.0, duration_ms=dur(MUSIC), keys=[[t, v] for t, v in main])]


def sfx_plan(plan, ov):
    A, cs, ce = plan.at, plan.chapter_start, plan.chapter_end
    sf = []

    def add(name, start, vol, dur=None, loop=False, fade=250):
        ext = ".wav" if name in ("drone", "bass-hit", "room-tone") else ".mp3"
        alias = {"boots": "boots-b", "page": "page-b", "confetti": "confetti-b", "sting": "sting-b"}
        f = SFXD + alias.get(name, name) + ext
        sf.append(dict(file=f, start=int(max(0, start)), dur=int(dur or 2500), volume=vol, loop=loop, fade=fade))

    # chapter titles: whoosh on every card (and nothing on the close, which has no card)
    for ch in plan.breaks:
        add("whoosh", plan.card_start(ch) - 80, 0.30, 1600, fade=500)
    # hook: low rising drone, bass hit on the Ella reveal
    rv = A("Hook 3", "then") - 120
    add("drone", 0, 0.30, rv, fade=900)
    add("bass-hit", rv + 120, 0.62, 2200, fade=500)
    add("whoosh", rv - 250, 0.25, 1300, fade=400)
    add("bass-hit", A("Hook 1", "seven", offset=-100), 0.30, 1800, fade=400)
    add("ding", A("Hook 1", "no one"), 0.22, 1800)
    add("room-tone", 0, 0.05, plan.card_start(1), loop=True, fade=1000)
    # ch1: stat dings / cash register on every record stat, crowd on 23
    L = A("Record 1", "23")
    for t in [L - 2400, L - 1850, L - 1300]:
        add("ding", t, 0.12, 900, fade=200)
    add("cash", L, 0.26, 3000, fade=500)
    add("cheer", L + 150, 0.20, 3200, fade=900)
    add("cash", A("Record 1", "68") - 100, 0.20, 2500)
    add("cash", A("Record 2", "the old") + 1700, 0.22, 3000)
    add("cash", A("Record 3", "24th"), 0.24, 3000)
    for t in [A("Record 4", "old"), A("Record 4", "bar"), A("Record 4", "ella")]:
        add("ding", t, 0.14, 1500)
    for blk in []:
        pass
    # ch2: country guitar + Nashville city hum
    add("guitar-amb", cs(2), 0.11, ce(2) - cs(2), loop=True, fade=1200)
    add("city-hum", cs(2), 0.07, ce(2) - cs(2), loop=True, fade=1200)
    # ch3: bar ambience, boots, pin pops
    add("bar-amb", cs(3), 0.10, ce(3) - cs(3), loop=True, fade=1200)
    add("boots", A("Song 2", "two steps"), 0.22, 3000, fade=500)
    for t in [A("Song 2", "tennessee"), A("Song 2", "texas")]:
        add("pop", t, 0.35, 700, fade=60)
    add("whoosh", A("Song 3", "tennessee") - 450, 0.22, 1300, fade=400)
    # ch4: quiet studio, soft acoustic guitar
    add("room-tone", cs(4), 0.08, ce(4) - cs(4), loop=True, fade=1200)
    add("guitar-soft", cs(4), 0.09, ce(4) - cs(4), loop=True, fade=1500)
    # ch5: calendar page flips, ticking clock
    add("page", A("Harder 2", "december") - 100, 0.28, 1400, fade=100)
    add("page", A("Harder 2", "multiple"), 0.24, 1400, fade=100)
    add("clock", A("Harder 3", "week"), 0.16, 6000, fade=500)
    add("ding", A("Harder 3", "20"), 0.18, 1800)
    # ch6: cash register on each stat, pin pops, applause on the awards, celebratory sting
    add("sting", cs(6) + GAP_MS - 200, 0.22, 3800, fade=600)
    for ph in ["41", "34", "23", "18"]:
        add("cash", A("Else 2", ph) - 100, 0.17, 2300, fade=400)
    add("cash", A("Else 3", "712") + 600, 0.20, 2500)
    add("cash", A("Else 4", "no one"), 0.20, 2300)
    for key in ["u", "canada", "australia", "netherlands"]:
        add("pop", A("Else 4", key) if key != "u" else A("Else 4", "it hit"), 0.35, 700, fade=60)
    add("cash", A("Else 5", "seven"), 0.20, 2300)
    add("applause", A("Else 5", "seven") + 600, 0.24, 3800, fade=800)
    add("cheer", A("Else 5", "female"), 0.22, 3500, fade=800)
    add("applause", A("Else 5", "she also") if False else A("Else 5", "american"), 0.20, 3600, fade=800)
    # ch7: notification pings on each point, crowd debate
    add("debate", cs(7), 0.08, ce(7) - cs(7), loop=True, fade=1200)
    for t in [A("Why 2", "first"), A("Why 3", "second"), A("Why 4", "third")]:
        add("notif", t, 0.20, 1800, fade=200)
    # ch8: soft concert crowd
    add("concert", cs(8), 0.08, ce(8) - cs(8), loop=True, fade=1500)
    # close: celebration
    qs, qd = plan.final_quote
    add("cheer", qs + 1500, 0.20, 4500, fade=900)
    add("sting", cs(9) + 100, 0.20, 3800, fade=600)
    add("confetti", plan.total - 1100, 0.30, 2400, fade=300)
    add("cheer", plan.total - 1200, 0.18, 2400, fade=500)
    return sf


def whoosh_on_cuts(plan, blocks, sf):
    """Quick whoosh on every cut in the fast Vox sections (record + rapid-fire stats)."""
    for b in blocks:
        if b["ch"] in (1, 6):
            for s in b["slots"][1:]:
                sf.append(dict(file=SFXD + "whoosh.mp3", start=int(s["start"] - 60), dur=1000, volume=0.11, loop=False, fade=250))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    data = json.load(open("out/langley.json", encoding="utf-8"))
    words = [tuple(w) for w in json.load(open("out/langley-words.json"))]
    plan = Plan(data, words)
    pauses_src = speech_pauses(plan)
    pauses_out = [plan.T(p) for p in pauses_src]
    # the silences we insert are pauses too (a cut inside them is fine)
    plan_cuts, st = build_cuts(plan, pauses_out)
    blocks = assign_media(plan, plan_cuts)
    ov = overlays(plan)
    ov.sort(key=lambda x: x["start"])

    cuts = [0] + [b for b, _ in plan.pauses] + [plan.voice_end]
    segs = [dict(src_start=cuts[i], src_end=cuts[i + 1], out_start=cuts[i] + sum(g for _, g in plan.pauses[:i])) for i in range(len(cuts) - 1)]
    speech = json.load(open("out/langley-speech.json"))
    sf = sfx_plan(plan, ov)
    whoosh_on_cuts(plan, blocks, sf)
    # hard cut into the fastest section after the black beat
    for b in blocks:
        if b["ch"] == 6:
            b["slots"][0]["hard"] = True
    total = plan.total
    out = dict(
        title=data["title"], channel=data["channel"], fps=FPS, total_ms=total,
        voice=dict(file=VOICE, segments=segs, speech=[[plan.T(a), plan.T(b)] for a, b in speech]),
        chapters=[dict(ch=c, start=plan.chapter_start(c) if c else 0, end=plan.chapter_end(c), **CHAPTERS[c]) for c in range(plan.n_chapters + 1)],
        blocks=blocks, overlays=ov, music=music_plan(plan, ov), sfx=sf,
    )
    json.dump(out, open("renders/langley.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    print(f"total {total/1000:.1f}s ({total*FPS//1000} frames); {sum(len(b['slots']) for b in blocks)} cuts")
    print(f"cuts within {TOL_MS}ms of a speech pause: {st['ok']}/{st['total']} (worst {st['worst']}ms)")
    print("near-silence before chapter", plan.near_ch, "at", plan.break_out(plan.near_ch) / 1000)
    for c in out["chapters"]:
        n = [s for b in blocks if b["ch"] == c["ch"] for s in b["slots"]]
        miss = sum(1 for s in n if s["type"] == "none")
        durs = [(s["end"] - s["start"]) / 1000 for s in n]
        print(f'  ch{c["ch"]} {c["start"]/1000:6.1f}-{c["end"]/1000:6.1f}s cuts={len(n):2d} min={min(durs):.1f}s avg={sum(durs)/len(durs):.1f}s unique={len({s["file"] for s in n if s["type"]!="none"}):2d} empty={miss}')
    for x in ov:
        print(f'  {x["start"]/1000:7.1f}s +{x["dur"]/1000:4.1f}  {x["kind"]:10s} {x.get("text") or x.get("name") or x.get("title") or ""}')


if __name__ == "__main__":
    main()
