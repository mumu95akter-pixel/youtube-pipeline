"""Remotion props for Allison Mack: public/data/slot_map.json -> renders/allison-mack.json.
  slots     one visual item per placed asset (video clip / stock / photo / live card / pre-rendered MP4), frame-exact,
            contiguous (each item ends where the next begins); ACT cards are pre-rendered MP4s in the scene gaps
  overlays  name straps and small source labels (clip channel, photo credit)
  sfx       paper / sub / shutter cues (mixed into the audio stem by tools/am_mix.py, not by Remotion)
  pre       pre-render jobs (B7): ACT cards, DOS pyramid (3 pieces), sentence chart (5 pieces) -> public/clips/am_pre_*.mp4
Card text is written here from the script (scripts/allison-mack-script-v2.txt); cue words sync reveals to the VO.
Usage: python tools/am_props.py
"""
import json
import os
import re

from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "public", "data")
SM = json.load(open(os.path.join(D, "slot_map.json"), encoding="utf-8"))
VW = json.load(open(os.path.join(D, "vo_words.json"), encoding="utf-8"))["words"]
META = json.load(open(os.path.join(ROOT, "out", "allison-mack", "clip_meta.json"), encoding="utf-8"))
PICKS = json.load(open(os.path.join(D, "picks.json"), encoding="utf-8"))
CLIPS = json.load(open(os.path.join(D, "clips.json"), encoding="utf-8"))
SFXJ = json.load(open(os.path.join(D, "sfx.json"), encoding="utf-8"))
FPS = 30
TOTAL_F = int(round(SM["summary"]["runtime_s"] * FPS))
F = lambda t: int(round(t * FPS))  # noqa: E731

GARAUFIS = "Sentencing statement, Judge Nicholas Garaufis, June 2021"
CBC25 = "Allison Mack, “Allison After NXIVM” (CBC podcast), 2025"
JUDGE_LIST = "Judge Nicholas Garaufis, sentencing, June 2021"

# ---- card content. kind -> component in src/am/Cards.jsx (pre-rendered kinds in src/am/Pre.jsx).
# cues: list of [text, cue word] - the line appears when that word is spoken (first match inside the card's time).
# *word* = accent colour.
CARDS = {
    "wave01": dict(kind="wave", label="A recording", sub="described in court filings"),
    "wave02": dict(kind="wave", label="The recording", sub="a conversation between Mack and Raniere"),
    "guide01": dict(kind="statement", label="the sentencing guidelines", text="*14 – 17½* years"),
    "quote01": dict(kind="quote", text="In the language of DOS, you were a slave as well as a master.", src=GARAUFIS),
    "dots01": dict(kind="dots", label="almost two years"),
    "file01": dict(kind="file", label="collateral"),
    "sm01": dict(kind="statement", text="SLAVE · or · MASTER", size=110),
    "yrs01": dict(kind="statement", text="*14* years?|*3* years?", cue=["14", "three"]),
    "ident01": dict(kind="ident"),
    "born01": dict(kind="date", label="Allison Mack · born", text="July 29, 1982"),
    "claim01": dict(kind="note", label="her account · The Hidden Third, 2025", text="She didn't name the show or the people."),
    "att01": dict(kind="statement", text="Attention = *work*|Attention = *danger*", cue=["work", "dangerous"]),
    "date0301": dict(kind="date", label="The WB", text="October 2001"),
    "sv01": dict(kind="statement", text="SMALLVILLE|2001 – 2011", size=110),
    "chloe01": dict(kind="note", label="Chloe Sullivan", text="a character created for the show"),
    "sv02": dict(kind="statement", text="9 seasons|back for the 2011 finale", size=84),
    "tell01": dict(kind="quote", text="Okay, if you think I'll like it, I'll do it.", src="Her account, paraphrased (CBC, 2025)"),
    "stamp01": dict(kind="stamp", cues=[["2006", "2006"], ["JNESS", "called"], ["NXIVM", "company"]]),
    "kreuk01": dict(kind="note", label="for the record", text="Kristin Kreuk has never been charged with any crime."),
    "found01": dict(kind="date", label="founded · near Albany, NY", text="1998"),
    "count01": dict(kind="count", value=16000, prefix="≈", label="people took the courses", src="The New York Times"),
    "vang01": dict(kind="statement", text="“Vanguard”", size=110, fast=True),
    "sash01": dict(kind="sash", label="rank, shown by sash colour"),
    "bow01": dict(kind="statement", text="They bowed."),
    "funnel01": dict(kind="funnel", cues=[["pay for more courses", "paying"], ["bring in more people", "bringing"]]),
    "watson01": dict(kind="note", label="Emma Watson", text="No public reply."),
    "quote02": dict(kind="quote", text="In the language of DOS, you were *a slave* as well as a master.", src=GARAUFIS),
    "leash01": dict(kind="statement", text="Holding the leash|— or wearing it?", cue=["holding", "wearing"]),
    "both01": dict(kind="statement", text="Both.", size=140),
    "time01": dict(kind="timeline", a="late 2015", b="mid-2017"),
    "doj01": dict(kind="list", label="what she admitted to doing", src="U.S. Department of Justice · court record", cues=[
        ["recruited women into *DOS*", "recruited"], ["called it a women's empowerment group", "empowerment"],
        ["said Raniere wasn't involved", "involved"], ["didn't say what would be expected", "expected"], ["took their *collateral*", "collateral"]]),
    "judge01": dict(kind="list", label="one woman's collateral", src=JUDGE_LIST, cues=[
        ["an explicit video", "explicit"], ["signed credit card authorizations", "signed"],
        ["letters falsely accusing a family member of abuse", "letters"], ["the rights to a family heirloom", "rights"]]),
    "assign01": dict(kind="statement", text="The assignments"),
    "judge02": dict(kind="list", label="the assignments", src=JUDGE_LIST, cues=[
        ["extreme sleep and food deprivation", "sleep"], ["cut off from places and people", "cut"],
        ["unpaid work — often for Mack herself", "unpaid"]]),
    "arrow01": dict(kind="arrow"),
    "nicole01": dict(kind="witness", name="“Nicole”", label="identified in court only by her first name", src="testimony at Raniere's trial, 2019"),
    "jay01": dict(kind="witness", name="“Jay”", label="the name used for her in court", src="testimony at Raniere's trial, 2019"),
    "date0727": dict(kind="date", text="March 2017"),
    "tat01": dict(kind="statement", text="Told: a small tattoo.|A symbol of *sisterhood.*", size=84, cue=["tattoo", "symbol"]),
    "doj02": dict(kind="statement", text="A doctor used a cauterizing device.", size=80),
    "doj03": dict(kind="note", label="source", text="— according to the U.S. Department of Justice"),
    "sym01": dict(kind="note", label="note", text="The symbol is not shown in this video."),
    "sym02": dict(kind="statement", label="according to prosecutors", text="It contained *Raniere's* initials.", size=84),
    "health01": dict(kind="statement", label="New York State Department of Health", text="Declined to act."),
    "nyt01": dict(kind="headline", text="Inside a Secretive Group Where Women Are Branded", src="The New York Times · October 17, 2017"),
    "map01": dict(kind="map", label="Puerto Vallarta, Mexico"),
    "date0909": dict(kind="date", label="Raniere picked up in Mexico", text="March 25, 2018"),
    "charge0911": dict(kind="list", label="Keith Raniere · charged", src="U.S. Department of Justice", all_at_once=True, cues=[
        ["sex trafficking", None], ["sex trafficking conspiracy", None], ["forced labor conspiracy", None]]),
    "date0912": dict(kind="date", label="FBI arrests Allison Mack · Brooklyn", text="April 20, 2018"),
    "chg01": dict(kind="list", label="Allison Mack · charged (not convicted)", src="U.S. Department of Justice", all_at_once=True, cues=[
        ["sex trafficking", None], ["sex trafficking conspiracy", None], ["forced labor conspiracy", None]]),
    "min01": dict(kind="statement", text="If convicted:|at least *15 years*", cue=["if", "15"]),
    "bond01": dict(kind="statement", text="$5,000,000 bond", size=96),
    "date1001": dict(kind="date", label="Allison Mack pleads guilty", text="April 8, 2019"),
    "plea01": dict(kind="list", label="pleaded guilty", src="U.S. Department of Justice", cues=[
        ["racketeering", "racketeering"], ["racketeering conspiracy", "conspiracy"]]),
    "wrong01": dict(kind="quote", text="I was wrong.", src="Allison Mack, in court, April 2019"),
    "pros01": dict(kind="quote", text="significant, detailed and highly corroborated information", src="Prosecutors, court filing, 2021"),
    "never01": dict(kind="statement", text="Never called to testify."),
    "date1024": dict(kind="date", label="Keith Raniere · guilty on every count", text="June 19, 2019"),
    "conv01": dict(kind="list", label="Keith Raniere · convicted", src="U.S. Department of Justice", cues=[
        ["racketeering", "racketeering"], ["sex trafficking", "trafficking"], ["forced labor conspiracy", "forced"], ["wire fraud conspiracy", "wire"]]),
    "minor01": dict(kind="note", label="court record", text="Part of the racketeering case: the sexual exploitation of a 15-year-old girl."),
    "date1028": dict(kind="date", label="Keith Raniere sentenced", text="October 27, 2020"),
    "date1101": dict(kind="date", label="Allison Mack sentenced", text="June 30, 2021"),
    "letter01": dict(kind="letter", label="her letter to the judge · 2021", cues=[
        ["She threw herself into Raniere's teachings.", "thrown"],
        ["The biggest mistake and greatest regret of her life.", "biggest"],
        ["“the nefarious and emotionally abusive schemes of a twisted man”", "nefarious"]]),
    "m36": dict(kind="statement", text="*36* MONTHS", size=150, fast=True),
    "terms01": dict(kind="list", label="also", src="Judgment, June 30, 2021", cues=[
        ["3 years supervised release", "plus"], ["1,000 hours community service", "thousand"], ["$20,000 fine", "fine"]]),
    "date1121": dict(kind="date", label="reports to prison · Dublin, California", text="September 13, 2021"),
    "rel01": dict(kind="date", label="released early", text="July 3, 2023"),
    "rel02": dict(kind="statement", text="1 year, 9 months", size=96),
    "sm02": dict(kind="statement", text="SLAVE · or · MASTER", size=110),
    "q00": dict(kind="statement", text="She didn't play the victim.", size=84),
    "q01": dict(kind="quote", text="I don't see myself as innocent.", src=CBC25),
    "q02": dict(kind="statement", label="how she described herself back then", text="not kind · aggressive · abusive", size=88, cue=["kind", "aggressive", "abusive"]),
    "q03": dict(kind="quote", text="a power tool that I had to get people to do what I wanted", src=CBC25),
    "q04": dict(kind="quote", text="very effective in moving Keith's vision forward", src=CBC25),
    "q05": dict(kind="quote", text="I was excited by the power that I felt having these young, beautiful women look to me and listen to me.", src=CBC25),
    "master01": dict(kind="statement", text="The master.", size=120),
    "q06": dict(kind="quote", text="a very stereotypical grooming process", src=CBC25),
    "slave01": dict(kind="statement", text="The slave.", size=120),
    "quote03": dict(kind="quote", text="In the language of DOS, you were a slave as well as a master.", src=GARAUFIS, coda="Both things are true. Neither cancels the other out.", coda_cue="both"),
    "now01": dict(kind="statement", text="Where are they now", size=96),
    "app01": dict(kind="list", label="October 2025 · U.S. Court of Appeals", src="on Raniere's bid for a new trial", cues=[["“no merit”", "merit"]]),
    "date1306": dict(kind="date", label="U.S. Supreme Court declines Raniere's case", text="October 5, 2026"),
    "wed01": dict(kind="date", label="married", text="June 2025"),
    "joined01": dict(kind="statement", text="Two people defined by the worst thing they joined.", size=76),
    "shake01": dict(kind="pause"),
    "enough01": dict(kind="statement", text="Was *three years* enough?", size=100),
    "end01": dict(kind="end"),
}
# pre-rendered (B7)
PRE = {"pyr": "pyr", "pyr2": "pyr2", "pyr3": "pyr3", "chart01": "chart", "chart02": "chart", "chart03": "chart", "chart04": "chart", "chart05": "chart"}
PYR_CUES = [("dos", "called"), ("latin", "Latin"), ("vow", "vow"), ("pyramid", "pyramid"), ("slaves", "bottom"), ("masters", "Above"),
            ("grow", "recruit"), ("top", "top"), ("man", "One"), ("raniere", "Renier", 1), ("women", "Every", 1), ("womenonly", "woman", 1),
            ("collateral", "collateral"), ("secrets", "damaging"), ("money", "money"), ("photos", "explicit"), ("threat", "left"),
            ("firstline", "Directly"), ("mack", "Alison")]
PYR2_CUES = [("slave", "slave"), ("vow", "vow"), ("collateral", "collateral")]
CHART_STAGE = {"chart01": 1, "chart02": 2, "chart03": 3, "chart04": 4, "chart05": 5}

# ---- overlays
NAMES = {  # uid -> (name, role)
    "08-02.1": ("Sarah Edmondson", "former NXIVM member"),
    "11-18.1": ("Clare Bronfman", "NXIVM funder"),
    "11-19.1": ("Nancy Salzman", "NXIVM co-founder"),
    "13-09.1": ("Sarah Edmondson", "2018"),
    "13-13.1": ("Frank Meeink", ""),
}
FIRST_NAME_KEYS = {"s04_kreuk_ie": ("Kristin Kreuk", "Smallville co-star"), "s04_kreuk_denial": ("Kristin Kreuk", "Smallville co-star")}
CH_SHORT = {"rgirl132": "Smallville promo (The WB)", "WNYT NewsChannel 13 Albany": "WNYT NewsChannel 13", "THR News": "The Hollywood Reporter",
            "Forbes Breaking News": "Forbes", "AP Archive": "AP"}
# SFX (brief: paper on <=20% of text reveals, sub on "120 years" and "thirty-six months", shutter on scene_09 photo reveals; vol <= 0.3)
PAPER_ON = ["quote01", "doj01", "judge01", "nyt01", "plea01", "pros01", "letter01", "conv01", "quote03", "app01", "judge02", "q01"]
SUB_AT = [("scene_10", "120"), ("scene_11", "36")]
SHUTTER_ON = ["09-04.1", "09-11.1"]
VOL = {"paper1": 0.3, "paper2": 0.3, "sub": 0.15, "shutter": 0.25}


def nrm(w):
    return re.sub(r"[^a-z0-9$]", "", w.lower())


def words_in(t0, t1):
    return [w for w in VW if t0 - 0.05 <= w["gstart"] < t1]


def cue_f(t0, t1, word, nth=0):
    """frame (relative to t0) where `word` is spoken inside [t0, t1); None if not found."""
    hits = [w for w in words_in(t0, t1) if nrm(w["word"]).startswith(nrm(word))]
    if len(hits) <= nth:
        return None
    return max(0, F(hits[nth]["gstart"]) - F(t0))


def spoken(t0, t1):
    return [dict(w=w["word"], f=F(w["gstart"]) - F(t0)) for w in words_in(t0, t1)]


def blur_bg(src, uid):
    out = os.path.join(ROOT, "public", "photos", f"{uid}_bg.jpg")
    if not os.path.exists(out):
        im = Image.open(os.path.join(ROOT, src)).convert("RGB")
        im = im.resize((480, int(480 * im.height / im.width)))
        w, h = 480, 270
        sc = max(w / im.width, h / im.height)
        im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1))
        im = im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))
        im = im.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.45))
        im.resize((1920, 1080)).save(out, quality=80)
    return f"photos/{uid}_bg.jpg"


def main():
    items, overlays, sfx, pre, errs = [], [], [], [], []
    assets = sorted(SM["assets"], key=lambda a: a["start"])
    moves = ["in", "panL", "out", "panR"]
    seen_keys = set()
    paper_n = 0
    for i, a in enumerate(assets):
        s0, s1 = F(a["start"]), F(a["end"])
        it = dict(id=a["uid"], startF=s0, durF=s1 - s0)
        k = a["kind"]
        if k == "C":
            c = CLIPS[a["uid"]]
            it.update(type="video", file=c["file"].replace("public/", ""), fromF=F(c["offset"]))
            if c["dur"] * FPS < it["fromF"] + it["durF"] - 1:
                errs.append(f"{a['uid']}: clip file too short ({c['dur']} s for {it['fromF']}+{it['durF']} f)")
            ch = META[a["key"]]["channel"]
            if it["durF"] >= 45:
                overlays.append(dict(kind="src", startF=s0 + 6, durF=it["durF"] - 12, text=CH_SHORT.get(ch, ch)))
            if a["key"] in FIRST_NAME_KEYS and "kreuk" not in seen_keys:
                seen_keys.add("kreuk")
                n, r = FIRST_NAME_KEYS[a["key"]]
                overlays.append(dict(kind="name", startF=s0 + 8, durF=min(it["durF"] - 10, 105), text=n, role=r))
        elif k == "S":
            p = PICKS[a["uid"]]
            it.update(type="video", file=p["file"].replace("public/", ""), fromF=0)
            if p["dur"] * FPS < it["durF"] - 1:
                errs.append(f"{a['uid']}: stock too short")
        elif k == "P":
            p = PICKS[a["uid"]]
            im = Image.open(os.path.join(ROOT, p["file"]))
            asp = im.width / im.height
            it.update(type="photo", file=p["file"].replace("public/", ""), move=moves[i % 4], fit="cover")
            if asp < 1.6:
                it.update(fit="contain", bg=blur_bg(p["file"], a["uid"]))
            cred = str(p.get("credit") or "")
            if p["licence"].startswith("CC") or p["licence"] == "Public domain":
                lab = f"Photo: {cred} · {p['licence']}" if p["licence"] != "Public domain" else f"Photo: {cred} (public domain)"
            else:
                lab = {"13-09.1": "Photo: Evan Aagaard / CBC"}.get(a["uid"], f"Image: {cred.replace('www.', '')}")
            overlays.append(dict(kind="src", startF=s0 + 6, durF=it["durF"] - 12, text=lab))
            if a["uid"] in ("05-15.1",):
                overlays[-1]["text"] = "Image: X (Twitter) post, via the Mirror"
        else:
            cid = a["id"]
            if cid in PRE:
                piece = PRE[cid]
                f = f"clips/am_pre_{cid}.mp4"
                job = dict(name=cid, piece=piece, durF=it["durF"], out=f"public/{f}")
                if piece == "pyr":
                    job["cues"] = {c[0]: cue_f(a["start"], a["end"], c[1], *c[2:]) for c in PYR_CUES}
                elif piece == "pyr2":
                    job["cues"] = {n: cue_f(a["start"], a["end"], w) for n, w in PYR2_CUES}
                elif piece == "chart":
                    job["stage"] = CHART_STAGE[cid]
                    job["cues"] = {"a": cue_f(a["start"], a["end"], "168"), "b": cue_f(a["start"], a["end"], "210"),
                                   "c": cue_f(a["start"], a["end"], "14")}
                for n, v in (job.get("cues") or {}).items():
                    if v is None and piece != "chart":
                        errs.append(f"{cid}: cue '{n}' not found")
                pre.append(job)
                it.update(type="video", file=f, fromF=0, pre=True)
            else:
                spec = CARDS.get(cid)
                if spec is None:
                    errs.append(f"{cid}: no card spec")
                    spec = dict(kind="statement", text=a["text"])
                p = dict(spec)
                if p.get("cues"):
                    p["cues"] = [[t, (0 if w is None else cue_f(a["start"], a["end"], w))] for t, w in p["cues"]]
                    for (t, w), (_, f) in zip(spec["cues"], p["cues"]):
                        if f is None and w is not None:
                            errs.append(f"{cid}: cue word '{w}' not spoken in the card's span")
                if p.get("cue"):
                    p["cueF"] = [cue_f(a["start"], a["end"], w) for w in p["cue"]]
                    if None in p["cueF"]:
                        errs.append(f"{cid}: statement cue missing {p['cue']} -> {p['cueF']}")
                if p.get("coda_cue"):
                    p["codaF"] = cue_f(a["start"], a["end"], p["coda_cue"])
                p["spoken"] = spoken(a["start"], a["end"])
                it.update(type="card", kind=p.pop("kind"), p=p)
                if cid in PAPER_ON:
                    paper_n += 1
                    nm = "paper1" if paper_n % 2 else "paper2"
                    sfx.append(dict(name=nm, file=SFXJ[nm]["file"], startF=s0 + 2, durF=F(SFXJ[nm]["duration_ms"] / 1000), vol=VOL[nm]))
        if a["uid"] in NAMES:
            n, r = NAMES[a["uid"]]
            overlays.append(dict(kind="name", startF=s0 + 8, durF=min(it["durF"] - 10, 105), text=n, role=r))
        if a["uid"] in SHUTTER_ON:
            sfx.append(dict(name="shutter", file=SFXJ["shutter"]["file"], startF=s0, durF=F(0.32), vol=VOL["shutter"]))
        items.append(it)
    # ACT cards (pre-rendered)
    for n, c in enumerate(SM["cards"], 1):
        s0, s1 = F(c["start"]), F(c["end"])
        num, title = c["text"].split(" · ")
        f = f"clips/am_pre_act{n}.mp4"
        pre.append(dict(name=f"act{n}", piece="act", durF=s1 - s0, out=f"public/{f}", act=num, title=title))
        items.append(dict(id=f"ACT{n}", startF=s0, durF=s1 - s0, type="video", file=f, fromF=0, pre=True))
    for sc, word in SUB_AT:
        w = next(x for x in VW if x["scene"] == sc and nrm(x["word"]) == word)
        sfx.append(dict(name="sub", file=SFXJ["sub"]["file"], startF=F(w["gstart"]) - 2, durF=F(3.7), vol=VOL["sub"]))
    # ACT cards run until the next scene's first picture (the 0.15 s after the card text ends)
    items.sort(key=lambda x: x["startF"])
    for j, it in enumerate(items[:-1]):
        if it["id"].startswith("ACT") and items[j + 1]["startF"] > it["startF"] + it["durF"]:
            it["durF"] = items[j + 1]["startF"] - it["startF"]
            next(q for q in pre if q["out"] == "public/" + it["file"])["durF"] = it["durF"]
    # contiguity: fill any gap with black (no frame without an owner), report overlaps
    items.sort(key=lambda x: x["startF"])
    out, t = [], 0
    for it in items:
        if it["startF"] > t:
            out.append(dict(id=f"gap{t}", type="black", startF=t, durF=it["startF"] - t))
        elif it["startF"] < t:
            errs.append(f"{it['id']} overlaps previous item by {t - it['startF']} f")
        out.append(it)
        t = it["startF"] + it["durF"]
    if t < TOTAL_F:
        out.append(dict(id="tail", type="black", startF=t, durF=TOTAL_F - t))
    gaps = [(x["startF"] / FPS, x["durF"]) for x in out if x["type"] == "black"]
    n_paper = sum(1 for x in sfx if x["name"].startswith("paper"))
    n_text = sum(1 for x in out if x["type"] == "card")
    vw = json.load(open(os.path.join(D, "vo_words.json"), encoding="utf-8"))
    mix = dict(vo=[dict(file=f"audio/vo48/{s['scene']}.wav", start=s["start"]) for s in vw["scenes"]],
               music=json.load(open(os.path.join(D, "music.json"), encoding="utf-8")))
    props = dict(totalF=TOTAL_F, fps=FPS, slots=out, overlays=sorted(overlays, key=lambda o: o["startF"]), sfx=sfx, pre=pre,
                 audio="audio/stems/am_mix.wav", mix=mix)
    os.makedirs(os.path.join(ROOT, "renders"), exist_ok=True)
    json.dump(props, open(os.path.join(ROOT, "renders", "allison-mack.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{len(out)} items ({n_text} live cards, {len(pre)} pre-rendered), {len(overlays)} overlays, {len(sfx)} sfx "
          f"(paper on {n_paper}/{n_text} text cards = {100 * n_paper / n_text:.0f}%), total {TOTAL_F} f")
    print("black gaps (s, frames):", gaps)
    print(f"{len(errs)} errors")
    for e in errs:
        print("  ", e)


if __name__ == "__main__":
    main()
