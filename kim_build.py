"""Build the edit plan for "Lewis Hamilton Called Kim His Girlfriend. Then Her Book Dropped"
-> renders/kim.json

Inputs (all local):
  public/audio/scene_01-07.wav           per-scene voiceover
  public/audio/music_groove.mp3          On The Flip
  public/audio/music_sly.mp3             The Great Pig In The Sty
  public/audio/music_calm.mp3            Clean Soul (Kevin MacLeod)
  public/audio/sfx_cartoon.mp3           Demented 90s Cartoon Theme (sting)
  public/clips/kim_scene_XX_NN.mp4       pre-cut clips with 0.5s handles
  public/assets/kim/scene-NN/            images, stock video, sfx
  out/kim/words_NN.json pauses_NN.json   ASR + librosa caches
  out/kim/clips.json                     clip metadata
  out/kim/clip_words.json                clip ASR

Usage: py kim_build.py
"""
import json, math, os, re, subprocess
import soundfile as sf
import voice_sync

OUT = "out/kim"
FPS = 30
GAP = 600       # breath between scenes
GAP_TITLE = 1200  # longer gap before chapter title cards
TITLE_MS = 1800   # chapter card duration
BITE_LEAD, BITE_TAIL = 300, 450
TOL = 300

# Scene names and which scenes get chapter titles
names = {
    1: None,              # no chapter title
    2: "Not My Book",
    3: "Uganda, 2018",
    4: "In Her Own Words",
    5: "What's Left Out",
    6: "The Word",
    7: None,              # no chapter title (location tag instead)
}
TITLED = {2, 3, 4, 5, 6}
BLACK_GAP = {3}  # 1s black before this scene

# ------------------------------------------------------------------ load ASR
os.makedirs(OUT, exist_ok=True)

def _load(path, default):
    return json.load(open(path)) if os.path.exists(path) else default

WORDS = {}
PAUSES = {}
for n in range(1, 8):
    wp = f"{OUT}/words_{n:02d}.json"
    pp = f"{OUT}/pauses_{n:02d}.json"
    WORDS[n] = _load(wp, [])
    PAUSES[n] = _load(pp, {"pauses": [], "lead_ms": 0, "tail_ms": 0})

CLIPW_raw = _load(f"{OUT}/clip_words.json", {})
# remap keys: strip "kim_scene_" prefix + ".mp4" if present
CLIPW = {}
for k, v in CLIPW_raw.items():
    bare = k.replace("kim_scene_", "").replace(".mp4", "")
    CLIPW[bare] = v

# ------------------------------------------------------------------ load clips
clips_raw = _load(f"{OUT}/clips.json", [])
CLIPS = {}
n_counter = {}
for r in clips_raw:
    s = r["scene"]
    n_counter[s] = n_counter.get(s, 0) + 1
    key = f"clips/kim_scene_{s:02d}_{n_counter[s]:02d}.mp4"
    r["file"] = key
    CLIPS[key] = r

# ------------------------------------------------------------------ LUFS / gain normalisation
def lufs(path):
    res = subprocess.run(
        ["ffmpeg", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
        capture_output=True, text=True
    ).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", res)
    return float(m[-1]) if m else -18.0

LUFS_CACHE_FILE = f"{OUT}/lufs.json"
LU = _load(LUFS_CACHE_FILE, {})
AUDIO_FILES = (
    [f"audio/scene_{n:02d}.wav" for n in range(1, 8)] +
    ["audio/music_groove.mp3", "audio/music_sly.mp3",
     "audio/music_calm.mp3", "audio/sfx_cartoon.mp3"]
)
for f in AUDIO_FILES:
    if f not in LU and os.path.exists("public/" + f):
        LU[f] = lufs("public/" + f)
json.dump(LU, open(LUFS_CACHE_FILE, "w"))
TARGET = -18.0
g = lambda f: 10 ** ((TARGET - LU.get(f, TARGET)) / 20)

# ------------------------------------------------------------------ duration
DUR = {}
for n in range(1, 8):
    wf = f"public/audio/scene_{n:02d}.wav"
    if os.path.exists(wf):
        DUR[n] = int(sf.info(wf).duration * 1000)
    else:
        DUR[n] = 30000  # fallback
missing = []

# ------------------------------------------------------------------ ASR helpers
def tok(s):
    return voice_sync.tokens(s)

def find(n, phrase, nth=0):
    want = tok(phrase)
    toks = [w[0] for w in WORDS[n]]
    hits = [i for i in range(len(toks) - len(want) + 1) if toks[i:i+len(want)] == want]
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

# ------------------------------------------------------------------ clip helpers
def clip_item(n, k):
    key = f"clips/kim_scene_{n:02d}_{k:02d}.mp4"
    if key not in CLIPS:
        return dict(type="video", file=key, in_ms=500, play_ms=5000,
                    grade="archive", w=1920, h=1080, ref=f"kim_scene_{n:02d}_{k:02d}")
    c = CLIPS[key]
    dur = int((c["end"] - c["start"]) * 1000)
    return dict(type="video", file=key, in_ms=500, play_ms=dur,
                grade="archive", w=1920, h=1080, ref=f"kim_scene_{n:02d}_{k:02d}")

def img_item(n, name):
    d = f"public/assets/kim/scene-{n:02d}"
    if os.path.isdir(d):
        files = [f for f in os.listdir(d) if f.startswith(name)]
        if files:
            f = f"assets/kim/scene-{n:02d}/{files[0]}"
            try:
                from PIL import Image
                w, h = Image.open("public/" + f).size
            except Exception:
                w, h = 1920, 1080
            return dict(type="image", file=f, w=w, h=h, ref=f"kim-scene-{n:02d}/{files[0]}")
    # fallback placeholder
    return dict(type="image", file=f"assets/kim/scene-{n:02d}/{name}.jpg", w=1920, h=1080, ref=f"kim-scene-{n:02d}/{name}")

def stock_item(n, k):
    f = f"assets/kim/scene-{n:02d}/stock-{k:02d}.mp4"
    return dict(type="video", file=f, in_ms=0, play_ms=9000, grade=None, w=1920, h=1080,
                ref=f"kim-scene-{n:02d}/stock-{k:02d}", stock=True)

# ------------------------------------------------------------------ scene config
# media: (type, ref_or_name, anchor_phrase_or_None, opts)
#   type: "c" = clip, "i" = image, "s" = stock
# ins: (phrase, kind, clip_ref)
# ov: (kind, anchor, dur_ms, offset_ms, params)
SC = {
    1: dict(cut=3.0, grade="warm", push=True,
        media=[
            ("c", 1, None, {"push": True, "grade": "archive"}),
            ("c", 2, "kim didn't tell that story", {"grade": "archive"}),
            ("i", "img-01", "three days before it came out", {}),
            ("c", 3, "lewis hamilton walked", {"grade": "archive"}),
            ("i", "img-02", "i'm a muse", {}),  # Whisper: "Amuse" -> "a muse"
        ],
        ins=[],
        tail=[("title", 4800)],
        ov=[
            # "According to a new biography" skipped by ASR; anchor on "kanye west"
            ("location", "kanye west is out there recording", 7000, 0,
             dict(text="UGANDA · OCTOBER 2018")),
            ("source",   "kanye west is out there recording", 9000, 0,
             dict(text="Citizen Kim (Viking, 2026)")),
            ("source",   "lewis hamilton walked",        4000, 0,
             dict(text="Austin press conference, Oct 24")),
        ],
    ),
    2: dict(cut=5.0, grade="warm",
        media=[
            ("i", "img-01", None, {}),
            ("c", 1, "five years inside her circle", {"grade": "archive"}),
            ("i", "img-02", "on jimmy kimmel", {}),
            ("c", 2, "it's a little scary", {"grade": "archive"}),
            ("i", "img-03", "and chris", {}),   # Whisper: "Kris" -> "chris"
            ("i", "img-04", "sit with that", {}),
        ],
        ins=[("it's a little scary", "bite", 2)],
        tail=[],
        ov=[
            ("name",     "journalist jonathan van meter",  3600, 0,
             dict(name="Jonathan Van Meter", role="Journalist, author")),
            # "three hundred and fifty two" -> ASR has "352" (numeral)
            ("stat",     "352 pages",    5600, 0,
             dict(to=352, text="Pages", sub="Viking · 2026")),
            ("timeline", "in 2019 van meter profiled",     18000, 0,
             dict(items=[
                 dict(year="2019", label="Vogue profile", at=0),
                 dict(year="Five years", label="Inside her circle", at=0, anchor="then he spent about five years"),
                 dict(year="2026", label="Citizen Kim published", at=0, anchor="viking put it out"),
             ])),
            ("kinetic",  "her show her posts her timing",  2800, -100,
             dict(words=["Her show.", "Her posts.", "Her timing."])),
            ("source",   "on jimmy kimmel she said",       5000, 0,
             dict(text="Jimmy Kimmel Live")),
        ],
    ),
    3: dict(cut=6.0, grade="cool", vig=0.72, grain=0.10,
        media=[
            ("c", 1, None, {"grade": "archive", "scan": True}),
            ("c", 2, "kanye was in uganda", {"grade": "archive", "scan": True}),
            ("i", "img-03", "officers came in with guns", {}),  # F5lOIR_8fpo is private; use Farnaz photo
            ("c", 4, "far jump says", {"grade": "archive"}),  # Whisper: "Farjam says" -> "far jump says"
            ("i", "img-01", "coverage of the book", {}),
        ],
        ins=[("the line that made every headline", "gunquote", None)],
        tail=[],
        ov=[
            # "it's farnaz farjam" -> Whisper: "it's far not as far jump"
            ("name",     "it's far not as far jump",   3600, 0,
             dict(name="Farnaz Farjam", role="Executive Producer, Keeping Up With the Kardashians")),
            ("source",   "here's her account",   8000, 0,
             dict(text="Account: Farnaz Farjam, per the book")),
            ("unconfirmed", "this is one producer's memory", 7000, 0,
             dict(text="UNCONFIRMED — one producer's account.\nKim and Kanye have not commented.")),
            ("timeline", "they divorced in 2022", 9000, -500,
             dict(items=[
                 dict(year="2018", label="Uganda trip", at=0),
                 dict(year="2022", label="Kim files for divorce", at=0, anchor="they divorced in 2022"),
             ])),
        ],
    ),
    4: dict(cut=5.0, grade="warm",
        media=[
            ("c", 1, None, {"grade": "archive"}),
            ("i", "img-01", "she says she was left with two", {}),
            ("i", "img-02", "kanye's mother donda", {}),
            ("c", 2, "she worries about him", {"grade": "archive"}),
            ("i", "img-03", "sweeping it away", {}),
        ],
        ins=[],
        tail=[],
        ov=[
            ("header",   "a lot it turns out",   3000, 0,
             dict(text="IN HER OWN WORDS")),
            ("quote",    "she says she was left with two pairs of shoes",  3000, 0,
             dict(text="Two.", attr="", size=180, scrim=0.7, centered=True)),
            # Whisper: "Bianca Censori" -> "bianca sensori"
            ("name",     "bianca sensori or through his manager", 3400, 0,
             dict(name="Bianca Censori", role="Kanye's wife")),
            ("quote",    "she was so nice",     5000, -200,
             dict(text='"She was so nice.\nShe was everything to him."',
                  attr="Kim Kardashian, on Donda West", size=72, scrim=0.65)),
            ("quote",    "i really just want him to win", 5000, -200,
             dict(text='"I really just want him to win."',
                  attr="Kim Kardashian", size=86, scrim=0.65)),
            ("quote",    "sweeping it away under the carpet", 5500, -300,
             dict(text='"sweeping it away,\nunder the carpet."',
                  attr="Kim Kardashian", size=80, scrim=0.7, carpet=True)),
            ("source",   "the famous makeover",  6000, 0,
             dict(text="Citizen Kim (Viking, 2026)")),
        ],
    ),
    5: dict(cut=4.5, grade="warm",
        media=[
            ("i", "img-01", None, {}),
            ("c", 1, "the backlash over that dress", {"grade": "archive"}),
            ("c", 2, "isn't in the book at all", {"grade": "archive"}),
            ("i", "img-02", "to be fair to the book", {}),
            ("i", "img-03", "kim says kris", {}),
        ],
        ins=[("kardashian's audacity is kept", "docreveal", None)],
        tail=[],
        ov=[
            ("document",  "los angeles review of books",  7000, -200,
             dict(text="LA Review of Books · Citizen Kim",
                  quote='"Kardashian\'s audacity is kept,\nbut its costs are carefully snipped out."')),
            ("name",      "that reviewer mj corey",  3400, 0,
             dict(name="MJ Corey", role="Critic, wrote a competing Kardashian book")),
            ("quote",     "made all of her mistakes on me", 5000, -300,
             dict(text='"made all of her mistakes on me\nand then perfected it by the time\nshe got to Kylie."',
                  attr="Kim, on Kris Jenner", size=68, scrim=0.65)),
            # Whisper: "frozen in fight-or-flight" -> "frozen in fighter flight"
            ("quote",     "frozen in fighter flight",  4800, -200,
             dict(text='"frozen in fight-or-flight."',
                  attr="Kim's therapist (2024)", size=90, scrim=0.65)),
            ("source",    "los angeles review of books",  6000, 0,
             dict(text="LA Review of Books")),
            ("source",    "kim says kris",  5000, 0,
             dict(text="Citizen Kim (Viking, 2026)")),
        ],
    ),
    6: dict(cut=2.0, cut_fast=1.8, fast_at="but watch how kim handles it", grade="bright",
        media=[
            ("c", 1, None, {"grade": "archive"}),
            ("c", 2, "kim in the passenger seat", {"grade": "archive"}),
            ("i", "img-02", "monaco in june", {}),  # 2kmsMQNu2wo is private; use Ferrari 44 image
            ("c", 4, "the ferrari garage in singapore", {"grade": "archive"}),
            ("c", 5, "on the grid in monaco", {"grade": "archive"}),
            ("i", "img-01", "the closest she came", {}),
            ("c", 6, "then at a press event in austin", {"grade": "archive", "audio": True, "vol": 1.0}),
            ("c", 7, "three days later kim posted", {"grade": "archive"}),
        ],
        ins=[
            ("ok so we're not talking today", "sting", None),
            ("he said the word", "hold", None),
        ],
        tail=[],
        ov=[
            ("placestrip",  None,  0, 0,
             dict(places=["ASPEN", "SUPER BOWL", "TOKYO", "MONACO", "IDAHO", "SINGAPORE"])),
            ("source",      "linked at a new year's eve party",  16000, 0,
             dict(text="Sky Sports F1 · Instagram")),
            ("kinetic",     "hints photos never the word",   2800, -100,
             dict(words=["Hints.", "Photos.", "Never the word."])),
            # Whisper: "forty-four" -> "44" (numeral)
            ("stat",        "44 is lewis's car number",  3600, 0,
             dict(big="44", text="His car number")),
            ("caption",     "my girlfriend's kids i love spending time with them", 4000, -200,
             dict(text='"My girlfriend\'s kids, I love spending time with them."', highlight="girlfriend")),
            ("name",        "sky's martin brundle asked her",  3200, 0,
             dict(name="Martin Brundle", role="Sky Sports F1")),
            ("nametag",     "he said he got them a dog",  4000, -200,
             dict(name="Halo", role="Golden retriever 🐕")),
            ("card",        "he said the word her reply was the dog",  4000, -200,
             dict(text="He said the word.\nHer reply was the dog.", size=80)),
            ("source",      "then at a press event in austin",  6000, 0,
             dict(text="Austin press conference, Oct 24")),
        ],
    ),
    7: dict(cut=4.0, grade="warm",
        media=[
            ("c", 1, None, {"grade": "archive"}),
            ("i", "img-01", "right now they're both in mexico city", {}),
            ("c", 2, "one was a biographer", {"grade": "archive"}),
            # Whisper: "Lewis" -> "louis" in scene_07; 2kmsMQNu2wo is private
            ("i", "img-02", "the other was louis", {}),
            ("i", "img-03", "one word girlfriend", {}),
        ],
        ins=[],
        tail=[("girlfriend", 5000), ("end", 8000)],
        ov=[
            ("location",   "right now they're both in mexico city",  5000, 0,
             dict(text="Mexico City")),
            ("source",     "tmz says there's no confirmation",  3500, 0,
             dict(text="TMZ")),
            ("callback",   "now step back",  18000, 0,
             dict(names=[
                 dict(name="Jonathan Van Meter", role="Biographer"),
                 dict(name="Lewis Hamilton", role="He said the word"),
                 dict(name="Kim Kardashian", role="Holds the pen"),
             ])),
            ("quote",      "one was a biographer",  4000, 0,
             dict(text='"a little scary."', attr="Kim Kardashian on the book", size=90, scrim=0.65)),
            ("source",     "one was a biographer",  4500, 0,
             dict(text="Jimmy Kimmel Live")),
        ],
    ),
}

# ------------------------------------------------------------------ timeline
class Scene:
    pass

S = {}
cursor = 0

for n in range(1, 8):
    cfg = SC[n]
    s = Scene()
    s.n = n
    s.cfg = cfg
    s.gap = 0 if n == 1 else (GAP_TITLE if n in TITLED else GAP)
    if n in BLACK_GAP:
        s.gap = GAP_TITLE
    s.gap_start = cursor
    s.voice0 = cursor + s.gap

    # cut points (bites / special inserts)
    s.cuts = []
    for phrase, kind, ref in cfg.get("ins", []):
        w = find(n, phrase)
        if not w:
            continue
        cut = pause_after(n, w[1])
        if kind == "bite":
            k = int(ref)
            item = clip_item(n, k)
            bare = f"kim_scene_{n:02d}_{k:02d}"
            words = CLIPW.get(bare, [])
            if words:
                a = max(0, words[0][1] - 250)
                b = words[-1][2] + 300
            else:
                a, b = 500, 500 + item["play_ms"]
            length = b - a
            s.cuts.append(dict(src=cut, gap=BITE_LEAD + length + BITE_TAIL,
                               kind="bite", item=item, in_ms=a, len=length, words=words))
        elif kind == "gunquote":
            s.cuts.append(dict(src=cut, gap=4200, kind="gunquote"))
        elif kind == "docreveal":
            s.cuts.append(dict(src=cut, gap=5000, kind="docreveal"))
        elif kind == "sting":
            s.cuts.append(dict(src=cut, gap=3000, kind="sting"))
        elif kind == "hold":
            s.cuts.append(dict(src=cut, gap=3500, kind="hold"))

    s.cuts.sort(key=lambda c: c["src"])
    s.ins_total = sum(c["gap"] for c in s.cuts)

    s.voice_end = s.voice0 + DUR[n] + s.ins_total
    s.tail_ms = sum(t[1] if t[0] not in ("bite",) else 0 for t in cfg.get("tail", []))
    s.tails = []
    t0 = s.voice_end
    for kind, *rest in cfg.get("tail", []):
        dur = rest[0]
        s.tails.append(dict(kind=kind, start=t0, dur=dur))
        t0 += dur
    s.end = t0
    S[n] = s
    cursor = s.end


def T(n, src):
    s = S[n]
    return s.voice0 + src + sum(c["gap"] for c in s.cuts if c["src"] <= src)

def phrase_t(n, phrase, nth=0):
    w = find(n, phrase, nth)
    return (T(n, w[0]), T(n, w[1])) if w else (None, None)

# ------------------------------------------------------------------ voice segments
voice = []
for n in range(1, 8):
    s = S[n]
    pos, out_pos = 0, s.voice0
    for c in s.cuts:
        f = f"audio/scene_{n:02d}.wav"
        voice.append(dict(file=f, src_start=pos, src_end=c["src"],
                          out_start=out_pos, gain=round(g(f), 4)))
        out_pos += c["src"] - pos + c["gap"]
        pos = c["src"]
    f = f"audio/scene_{n:02d}.wav"
    voice.append(dict(file=f, src_start=pos, src_end=DUR[n],
                      out_start=out_pos, gain=round(g(f), 4)))
voice = [v for v in voice if v["src_end"] - v["src_start"] > 50]

# ------------------------------------------------------------------ slots
slots = []
overlays = []
chapters = []
moves = ["in", "panL", "out", "panR", "rise"]
mv = 0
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
    d.pop("stock", None)
    slots.append(d)
    ref = d.get("ref")
    use_count[ref] = use_count.get(ref, 0) + 1
    last_used[ref] = len(slots)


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
    d_ = f"public/assets/kim/scene-{n:02d}"
    if not os.path.isdir(d_):
        return None
    pool = sorted(f for f in os.listdir(d_) if f.startswith("img-"))
    if not pool:
        return None
    cands = []
    for f in pool:
        name = f.rsplit(".", 1)[0]
        cands.append(img_item(n, name))
    pick = min(cands, key=lambda c: (use_count.get(c["ref"], 0), last_used.get(c["ref"], -1)))
    return dict(pick)


def split_slot(n, a, b, it, cfg):
    res = []
    cut_s = cfg["cut"]
    while b - a > 80:
        if it["type"] == "video":
            play = it.get("play_ms", 5000)
            e = a + play + 300 if b - a > play + 800 else b
        else:
            mx = max(7500, int(cut_s * 1700))
            if b - a > mx:
                e = snap_out(n, a + int(cut_s * 1000))
                e = max(a + 2600, min(e, b - 2600))
            else:
                e = b
        res.append((a, e, it))
        a = e
        if b - a > 80:
            nxt = filler(n, cfg)
            it = nxt if nxt else it
    return res


GRADE_MAP = {"warm": "warm", "cool": "cool", "bright": "bright", "archive": "archive"}


for n in range(1, 8):
    s, cfg = S[n], S[n].cfg
    gr = cfg["grade"]

    # Resolve media items (clip / image / stock) with their anchor times
    items = []
    for mtype, ref, at_phrase, opts in cfg.get("media", []):
        if mtype == "c":
            it = clip_item(n, ref)
        elif mtype == "i":
            it = img_item(n, ref)
        elif mtype == "s":
            it = stock_item(n, ref)
        else:
            continue
        it.update(opts)
        if at_phrase is None:
            st = s.gap_start if n not in BLACK_GAP else s.voice0
        else:
            w = find(n, at_phrase)
            if not w:
                continue
            st = snap_out(n, T(n, w[0]) - 120)
        items.append([st, it])
    items.sort(key=lambda x: x[0])

    # Build insert windows
    inserts = []
    for c in s.cuts:
        cs = s.voice0 + c["src"] + sum(x["gap"] for x in s.cuts if x["src"] < c["src"])
        inserts.append((cs, cs + c["gap"], c))
    first_start = s.gap_start if n not in BLACK_GAP else s.voice0
    bounds = [first_start]
    wins = []
    for ia, ib, c in inserts:
        wins.append((bounds[-1], ia))
        bounds.append(ib)
    wins.append((bounds[-1], s.voice_end))

    minlen = int(max(2.6, cfg["cut"] * 0.55) * 1000)

    for wi, (a, b) in enumerate(wins):
        if b - a < 80:
            continue
        its = [[st, it] for st, it in items if a <= st < b] if wi else \
              [[st, it] for st, it in items if st < b]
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
            en = kept[i+1][0] if i+1 < len(kept) else b
            if en - st < 80:
                continue
            for pa, pb, pit in split_slot(n, st, en, it, cfg):
                addslot(pa, pb, pit, gr)

    # Place inserts
    for cs, ce, c in inserts:
        if c["kind"] == "bite":
            it = dict(c["item"], in_ms=c["in_ms"], play_ms=c["gap"],
                      audio=True, vol=1.0, grade="archive")
            addslot(cs, ce, it, gr, fade=10)
            chunk, cc = [], []
            for w in c["words"]:
                if cc and (len(cc) >= 7 or w[1] - cc[-1][2] > 500):
                    chunk.append(cc)
                    cc = []
                cc.append(w)
            if cc:
                chunk.append(cc)
            for ch in chunk:
                txt = " ".join(x[0] for x in ch)
                txt = txt[0].upper() + txt[1:]
                txt = re.sub(r"\bi\b", "I", txt)
                ca = cs + (ch[0][1] - c["in_ms"])
                cb = cs + (ch[-1][2] - c["in_ms"]) + 350
                overlays.append(dict(kind="caption", start=int(ca),
                                     dur=int(max(900, cb - ca)), text=txt))
        elif c["kind"] == "gunquote":
            # 2s full black + the quote card
            addslot(cs, ce, dict(type="black", ref="black"), gr, fade=8)
            overlays.append(dict(kind="gunquote", start=int(cs + 400), dur=int(c["gap"] - 600),
                                 text='"One of the policemen had a gun\nto Kim\'s head."',
                                 attr="Farnaz Farjam, per Citizen Kim (unconfirmed)"))
        elif c["kind"] == "docreveal":
            addslot(cs, ce, dict(type="black", ref="black"), gr, fade=8)
            overlays.append(dict(kind="document", start=int(cs + 200), dur=int(c["gap"] - 400),
                                 headline="LA Review of Books",
                                 quote='"Kardashian\'s audacity is kept,\nbut its costs are carefully snipped out."'))
        elif c["kind"] == "sting":
            addslot(cs, ce, dict(type="black", ref="black"), gr, fade=6)
            overlays.append(dict(kind="sting", start=int(cs), dur=int(c["gap"])))
        elif c["kind"] == "hold":
            addslot(cs, ce, dict(type="black", ref="black"), gr, fade=8)

    if n in BLACK_GAP:
        addslot(s.gap_start, s.voice0, dict(type="black", ref="black"), gr, fade=12)

# Tails
for n in range(1, 8):
    s = S[n]
    for t in s.tails:
        if t["kind"] == "girlfriend":
            addslot(t["start"], t["start"] + t["dur"],
                    dict(type="black", ref="black"), "warm", fade=60)
            overlays.append(dict(kind="girlfriend", start=int(t["start"] + 600),
                                 dur=int(t["dur"] - 600)))
        elif t["kind"] == "title":
            overlays.append(dict(kind="videotitle", start=int(t["start"] + 300),
                                 dur=int(t["dur"] - 300),
                                 line1="Lewis Hamilton Called Kim His Girlfriend.",
                                 line2="Then Her Book Dropped"))
        elif t["kind"] == "end":
            addslot(t["start"], t["start"] + t["dur"],
                    dict(type="black", ref="black"), "warm", fade=60)
            overlays.append(dict(kind="endcard", start=int(t["start"]),
                                 dur=int(t["dur"]), channel="SENPAI", sub="Celebrity News"))

# Sort and extend slots to cover gaps
slots.sort(key=lambda x: (x["start"], 1 if x["type"] == "black" else 0))
total_ms = S[7].end
for i, sl in enumerate(slots):
    nxt = next((x["start"] for x in slots[i+1:] if x["start"] > sl["start"]), total_ms)
    sl["end"] = nxt
if slots:
    slots[-1]["end"] = total_ms

# ------------------------------------------------------------------ overlay timing
for n in range(1, 8):
    s, cfg = S[n], S[n].cfg

    if n in TITLED:
        overlays.append(dict(kind="chapter", start=int(s.gap_start),
                             dur=TITLE_MS, text=names[n],
                             solid=(n in BLACK_GAP)))

    for kind, at, dur, off, params in cfg.get("ov", []):
        if at is None:
            t0 = s.gap_start
        else:
            w = find(n, at)
            if not w:
                continue
            t0 = T(n, w[0])
        ov = dict(kind=kind, start=int(max(0, t0 + off)), dur=int(dur))

        # resolve timeline item anchors
        if kind == "timeline":
            p = dict(params)
            its = []
            for it in p["items"]:
                it = dict(it)
                if it.get("anchor"):
                    a0, _ = phrase_t(n, it["anchor"])
                    it["at"] = int(max(0, (a0 or t0) - ov["start"]))
                its.append(it)
            p["items"] = its
            ov.update(p)
        elif kind == "placestrip":
            ov.update(params)
        else:
            ov.update(params)
        overlays.append(ov)

    # Tail overlays
    for t in s.tails:
        if t["kind"] == "end":
            overlays.append(dict(kind="endcard", start=int(t["start"]),
                                 dur=int(t["dur"]), channel="SENPAI", sub="Celebrity News"))

# scene_07: location tag "Mexico City"
t_mex, _ = phrase_t(7, "right now they're both in mexico city")
if t_mex:
    overlays.append(dict(kind="location", start=int(t_mex - 200), dur=6000, text="Mexico City"))

# Retention hooks
HOOKS = [
    (30000,  "but here's what nobody talks about"),
    (60000,  "this is where it gets interesting"),
    (120000, "the biggest reveal isn't in the book"),
    (210000, "wait for the ending"),
]
for t_ms, text in HOOKS:
    overlays.append(dict(kind="hook", start=t_ms, dur=1800, text=text))

# ------------------------------------------------------------------ chapters (film look)
GRADE_VIGNETTE = {
    1: (0.55, 0.08), 2: (0.55, 0.07), 3: (0.72, 0.10),
    4: (0.55, 0.07), 5: (0.55, 0.07), 6: (0.45, 0.06), 7: (0.55, 0.08),
}
for n in range(1, 8):
    vig, grain = GRADE_VIGNETTE.get(n, (0.55, 0.08))
    chapters.append(dict(start=int(S[n].gap_start), end=int(S[n].end),
                         vignette=vig, grain=grain))

# ------------------------------------------------------------------ music
# Three beds + one sting
# Cue sheet (simplified):
# scene_01: NO music → On The Flip from "Three days before..." (swell 35% on "I'm Amuse")
# scene_02: On The Flip 12%; 0% under Kimmel clip; crossfade to Clean Soul on "Sit with that"
# scene_03: Clean Soul 8%, no swells; 2s silence on gun quote
# scene_04: Sly 10% for closet; crossfade to Clean Soul on "Donda?"; swell 18% on "lifting it up"
# scene_05: Sly 10-12%; Clean Soul for therapy line; hard cut to On The Flip on "Lewis took the pen"
# scene_06: On The Flip 15%; sting; duck under "girlfriend" bite; swell 40% on "Her reply was the dog"
# scene_07: On The Flip 12%; crossfade to Clean Soul on "step back"; 0% on "One word."; swell 35% on "Girlfriend."; fade out 8s

# Build music envelope as list of (time_ms, volume_fraction) key-value pairs per segment
def mseg(file_key, start_ms, end_ms, keys, src_off=0):
    return dict(
        file=f"audio/{file_key}.mp3",
        start=int(start_ms),
        end=int(end_ms),
        src_off=int(src_off),
        keys=[[int(k[0]), round(float(k[1]) * NORM.get(file_key, 1.0), 5)] for k in keys],
        fade_in=400,
        fade_out=800,
    )

NORM = {
    "music_groove": g("audio/music_groove.mp3"),
    "music_sly": g("audio/music_sly.mp3"),
    "music_calm": g("audio/music_calm.mp3"),
    "sfx_cartoon": g("audio/sfx_cartoon.mp3"),
}

# Helper: find phrase time in output timeline, fallback to scene start
def t_or(n, phrase, default_ms):
    t0, _ = phrase_t(n, phrase)
    return t0 if t0 is not None else default_ms

music_segs = []

# ON THE FLIP - groove bed
t_lewis_start = t_or(1, "three days before it came out", S[1].voice0 + DUR[1] // 2)
t_amuse       = t_or(1, "i'm a muse this is senpai", S[1].voice_end - 2000)  # Whisper: "Amuse" -> "a muse"
t_kimmel_bite = S[2].voice0  # approximate: Kimmel bite is in scene 2
t_sitwith     = t_or(2, "sit with that for a second", S[2].voice_end - 3000)
t_lewistook   = t_or(5, "louis took the pen too", S[5].voice_end - 1000)  # Whisper: "Lewis" -> "louis"
t_s6_start    = S[6].gap_start
t_brundle     = t_or(6, "ok so we're not talking today", S[6].voice0 + DUR[6] // 2)
t_sting_gap   = t_brundle + 1000  # after the sting
t_girlfriend  = t_or(6, "he said the word her reply was the dog", S[6].voice_end - 2000)
t_mexico_end  = t_or(7, "so keep an eye on the ferrari garage", S[7].voice0 + 5000)
t_stepback    = t_or(7, "now step back and look", S[7].voice0 + 8000)
t_cta         = t_or(7, "i'm amuse this has been senpai", S[7].voice_end - 3000)

groove_dur = 6 * 60 * 1000  # loops fine
sly_dur    = 4 * 60 * 1000
calm_dur   = 11 * 60 * 1000

# Groove: cold open is silent until Lewis teaser, then groove kicks in
music_segs.append(mseg("music_groove", t_lewis_start, t_sitwith,
    [(t_lewis_start, 0.00),
     (t_lewis_start + 500, 0.12),
     (t_amuse - 1000, 0.12), (t_amuse, 0.35), (t_amuse + 2000, 0.12),
     (t_sitwith - 500, 0.12), (t_sitwith, 0.00)]))

# Groove re-enters on "Lewis took the pen too" and runs through scene_06
music_segs.append(mseg("music_groove", t_lewistook, total_ms,
    [(t_lewistook, 0.00), (t_lewistook + 600, 0.12),
     (t_s6_start, 0.15),
     (t_brundle - 300, 0.15), (t_brundle, 0.00),     # 0% under Brundle clip
     (t_sting_gap + 200, 0.25),                        # 25% between recap beats
     (t_girlfriend - 1000, 0.25), (t_girlfriend, 0.40), (t_girlfriend + 2000, 0.15),  # swell
     (t_mexico_end, 0.12),
     (t_stepback, 0.00),                               # cut for stepback
     (t_cta, 0.15), (t_cta + 1000, 0.35),            # CTA swell on "This has been Senpai"
     (total_ms - 8000, 0.20), (total_ms, 0.00)]))     # 8s fade out

# CLEAN SOUL - calm bed
t_kimtold   = t_or(1, "kim didn't tell that story", S[1].voice0 + 2000)
t_uganda    = t_or(3, "start with the story", S[3].voice0)
t_coparent  = t_or(4, "kanye's mother donda", S[4].voice0 + 5000)
t_therapy   = t_or(5, "her therapists read", S[5].voice_end - 6000)  # Whisper: no apostrophe
t_therapy_end = t_or(5, "so yes it's gentle", S[5].voice_end - 3000)

# Clean Soul: scene_01 open (very brief: 0% before gun quote, 8% after)
music_segs.append(mseg("music_calm", S[1].voice0, t_lewis_start,
    [(S[1].voice0, 0.00),
     (t_kimtold, 0.08), (t_kimtold + 400, 0.08),
     (t_lewis_start - 600, 0.08), (t_lewis_start, 0.00)]))

# Clean Soul: scene_02 end
music_segs.append(mseg("music_calm", t_sitwith, t_lewistook,
    [(t_sitwith, 0.00), (t_sitwith + 600, 0.08),
     (S[3].voice_end - 200, 0.08), (S[3].voice_end, 0.00)]))

# Clean Soul: scene_04 after Donda mention
music_segs.append(mseg("music_calm", t_coparent, S[5].voice0,
    [(t_coparent, 0.00), (t_coparent + 600, 0.08),
     (S[4].voice_end - 1000, 0.08), (S[4].voice_end, 0.18),
     (S[5].voice0, 0.00)]))

# Clean Soul: therapy line in scene_05
music_segs.append(mseg("music_calm", t_therapy, t_therapy_end,
    [(t_therapy, 0.00), (t_therapy + 500, 0.08), (t_therapy_end - 400, 0.08), (t_therapy_end, 0.00)]))

# Clean Soul: scene_07 "step back" through close
music_segs.append(mseg("music_calm", t_stepback, total_ms,
    [(t_stepback, 0.00), (t_stepback + 600, 0.08),
     (t_cta - 2000, 0.08), (t_cta, 0.00)]))

# SLY BED (Great Pig) - scene_04 closet and scene_05 critics
t_closet  = t_or(4, "the famous makeover", S[4].voice0 + 1000)
t_two     = t_or(4, "she says she was left with two pairs", S[4].voice0 + 8000)
t_except  = t_or(5, "except some critics say", S[5].voice0)
t_kris_q  = t_or(5, "kim says kris", S[5].voice0 + 15000)
t_kris_end = t_or(5, "the book also says kim only started therapy", S[5].voice0 + 20000)

music_segs.append(mseg("music_sly", t_closet, t_coparent,
    [(t_closet, 0.00), (t_closet + 500, 0.10),
     (t_two - 600, 0.10), (t_two, 0.00), (t_two + 200, 0.10),  # cut half-beat before "Two."
     (t_coparent - 600, 0.10), (t_coparent, 0.00)]))

music_segs.append(mseg("music_sly", t_except, t_lewistook,
    [(t_except, 0.00), (t_except + 500, 0.10),
     (t_kris_q, 0.05),          # dip under Kris quote
     (t_kris_end, 0.10),
     (t_therapy - 300, 0.10), (t_therapy, 0.00),   # 0% under therapy line
     (t_therapy_end, 0.10),
     (t_lewistook - 600, 0.10), (t_lewistook, 0.00)]))

# CARTOON STING - once in scene_06 after Brundle
sfx_segs = []
sfx_json = _load(f"{OUT}/sfx.json", {})

def sfx_seg(name, start_ms, dur_ms, vol=1.0, loop=False):
    f = sfx_json.get(name, {}).get("file", f"assets/kim/sfx/{name}.mp3")
    if not f.startswith("assets/"):
        f = f"assets/kim/sfx/{name}.mp3"
    return dict(file=f, start=int(start_ms), dur=int(dur_ms), volume=vol, fade=80, loop=loop)

# Cartoon sting right after Brundle's line
sfx_segs.append(dict(file="audio/sfx_cartoon.mp3", start=int(t_sting_gap),
                     dur=2800, volume=0.20 * NORM["sfx_cartoon"], fade=80, loop=False))

# Transition SFX
t_01_02 = S[2].gap_start
t_05_06 = S[6].gap_start
sfx_segs.append(sfx_seg("ink_scratch", t_01_02 - 100, 800, 0.30))
sfx_segs.append(sfx_seg("ink_scratch", t_05_06 - 100, 800, 0.30))
sfx_segs.append(sfx_seg("whoosh_soft", t_01_02, 700, 0.25))
sfx_segs.append(sfx_seg("whoosh_soft", t_05_06, 700, 0.25))

# Scene transitions
for n in range(2, 8):
    if n == 3:
        continue  # 1s black - silence only
    sfx_segs.append(sfx_seg("whoosh_soft", S[n].gap_start, 600, 0.18))

# Impact SFX
t_two_card, _ = phrase_t(4, "she says she was left with two pairs")
if t_two_card:
    sfx_segs.append(sfx_seg("bass_hit", int(t_two_card + 500), 1200, 0.22))

t_gun_card = t_or(3, "the line that made every headline", S[3].voice0)
if t_gun_card:
    sfx_segs.append(sfx_seg("whoosh_deep", S[3].gap_start, 800, 0.18))

t_gf_card, _ = phrase_t(7, "one word girlfriend")
if t_gf_card:
    sfx_segs.append(sfx_seg("sting_subtle", int(t_gf_card - 200), 1500, 0.18))
    sfx_segs.append(sfx_seg("particle_shimmer", int(t_gf_card + 400), 2500, 0.14))

# ------------------------------------------------------------------ output
print(f"\nTotal duration: {total_ms/1000:.1f}s ({total_ms//60000}m {(total_ms%60000)//1000}s)")
print(f"Slots: {len(slots)}  Overlays: {len(overlays)}  Voice segs: {len(voice)}")
print(f"Music segs: {len(music_segs)}  SFX: {len(sfx_segs)}")

if missing:
    print(f"\nMissing phrase lookups ({len(missing)}) — ASR may not be run yet or phrases differ:")
    for n, p in missing[:20]:
        print(f"  scene_{n:02d}: '{p}'")

out = dict(
    total_ms=total_ms,
    fps=FPS,
    slots=slots,
    chapters=chapters,
    overlays=sorted(overlays, key=lambda x: x["start"]),
    voice=voice,
    music=music_segs,
    sfx=sfx_segs,
)
os.makedirs("renders", exist_ok=True)
json.dump(out, open("renders/kim.json", "w"), indent=1)
print(f"\nWrote renders/kim.json")
