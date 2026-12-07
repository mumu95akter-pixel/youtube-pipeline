"""Review documents for the Allison Mack video (B5 ledger + the review package's flag list and checklist).
  public/data/asset_ledger.md            every placed asset: slot(s), file, source, in/out, crop, licence
  out/allison-mack/review/flags.md       S1-S7 risks, unverified items, missing assets (hand-written FLAGS below + automatic checks)
  out/allison-mack/review/checklist.md   the brief's pre-render checklist, filled in
"""
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "public", "data")
REV = os.path.join(ROOT, "out", "allison-mack", "review")
SM = json.load(open(os.path.join(D, "slot_map.json"), encoding="utf-8"))
META = json.load(open(os.path.join(ROOT, "out", "allison-mack", "clip_meta.json"), encoding="utf-8"))
PICKS = json.load(open(os.path.join(D, "picks.json"), encoding="utf-8"))
CLIPS = json.load(open(os.path.join(D, "clips.json"), encoding="utf-8"))


def tc(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def ledger():
    L = ["# Asset ledger: Allison Mack", "",
         "One row per placed asset (B5: no asset is used twice; clip source ranges never overlap; build_slots.py checks both).",
         "Clip sources are listed by channel, title and video id only. The download URLs stay in out/allison-mack/clip_meta.json, which is never committed or run by Actions.", ""]
    L += ["## News clips (muted, B2 transcode, crops baked in)", "",
          "| asset | slot(s) | on screen | file | channel / title (video id) | source in-out | crop |", "|---|---|---|---|---|---|---|"]
    for a in SM["assets"]:
        if a["kind"] != "C":
            continue
        m = META[a["key"]]
        c = CLIPS[a["uid"]]
        crop = f"top {int(c['crop'][0] * 100)}%" if c["crop"] and c["crop"][1] == "top" else (
            f"bottom {int(c['crop'][0] * 100)}%" if c["crop"] else "none")
        L.append(f"| {a['uid']} | {', '.join(a['slots'])} | {tc(a['start'])}-{tc(a['end'])} | {c['file'].split('/')[-1]} | "
                 f"{m['channel']} / {m['title'].replace('|', '/')} ({m['id']}) | {a['in']:.2f}-{a['out']:.2f}s | {crop} |")
    L += ["", "## Stock video and photos", "",
          "| asset | slot(s) | on screen | file | source | creator / credit | licence | note |", "|---|---|---|---|---|---|---|---|"]
    for a in SM["assets"]:
        if a["kind"] not in "SP":
            continue
        p = PICKS[a["uid"]]
        L.append(f"| {a['uid']} | {', '.join(a['slots'])} | {tc(a['start'])}-{tc(a['end'])} | {p['file'].split('/')[-1]} | "
                 f"{p['page']} | {str(p['credit']).replace('|', '/')} | {p['licence']} | {p['note'].replace('|', '/')} |")
    L += ["", "## Text cards and graphics (built in Remotion; graphics pre-rendered to MP4 before the render)", "",
          "| asset | kind | slot(s) | on screen | text / description |", "|---|---|---|---|---|"]
    for a in SM["assets"]:
        if a["kind"] in "TG":
            L.append(f"| {a['uid']} | {'text' if a['kind'] == 'T' else 'graphic'} {a['id']} | {', '.join(a['slots'])} | "
                     f"{tc(a['start'])}-{tc(a['end'])} | {a['text'].replace('|', '/')} |")
    L += ["", "## ACT cards", ""] + [f"- {c['text']}: {tc(c['start'])}-{tc(c['end'])} (in the gap before {c['scene']})" for c in SM["cards"]]
    L += ["", "## Music (Kevin MacLeod, incompetech.com, CC BY 4.0)", "",
          "See public/data/music_plan.md for placement, offsets and levels."]
    music = json.load(open(os.path.join(D, "music.json"), encoding="utf-8"))
    titles = sorted({x.get("title") for x in (music.get("cues") or music.get("tracks") or []) if isinstance(x, dict) and x.get("title")})
    L += [f"- {t}" for t in titles] or ["- (see music_plan.md)"]
    L += ["", "## Voice-over", "", "- public/audio/vo48/scene_01..13.wav: Gemini TTS (voice Mako), normalised to -16 LUFS / -1.5 dBTP."]
    open(os.path.join(D, "asset_ledger.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    return titles


FLAGS = r"""
## A. Possible S1-S7 issues (my calls; please confirm or overrule)

1. **Raniere interview footage, via CBS (S6-adjacent / copyright).** s09_mexico_cbs carries the on-screen credit "KEITH RANIERE CONVERSATIONS". This is footage from Raniere's own interview series that CBS aired. Used in 01-21, 05-04, 05-19, 07-19 and 13-03 (about 12 s in total). You allowed the CBS 0:19-0:35 range. It is not from The Vow or Seduced, but it is the same source family. If you want it out, I can swap in the Raniere photo card (CBS 0:04-0:17) or the AP courtroom sketch.
2. **WNYT Raniere close-ups 1:02-1:15 (S6).** My clip notes marked 0:38-1:23 as unlabelled NXIVM archive footage, "similar to The Vow". 1:02-1:15 sits inside that stretch, and I had listed it as ✅ Raniere close-ups. You approved WNYT short shots for scene_05 (05-07, 05-08), but they are also used in 11-26 (4.3 s) and 13-08.2 (1.7 s). Approve all four, or I will switch 11-26 and 13-08.2 to the CBS Raniere photo card.
3. **09-11 (THR, 25.0-30.8 s): the last ~1.5 s is a Donoghue indictment quote card:** "The victims were then exploited, both sexually and for their labor, to the defendants' benefit." It is attributed and about the defendants, with no "convicted of sex trafficking" (S1 OK). It follows a Mack photo directly, though. I can end the clip before that card and fill the gap with the "If convicted: at least 15 years" text card. Your call.
4. **On-screen text with charged words (S7 check):** 09-01 shows the NYT headline "Inside a Secretive Group Where Women Are Branded" (headline text, no symbol). 10-25 reads "Raniere convicted: racketeering · sex trafficking · forced labor conspiracy · wire fraud conspiracy". That is Raniere's verdict, and the adjacent slots show no Mack image, so S1 holds. 10-26/27: "...the sexual exploitation of a 15-year-old girl (court record)" is text only, no image (S3). Nowhere on screen does it say "sex cult". You told me to keep the text cards as they are, so these are listed for completeness.
5. **Smallville/WB footage (S6 limit ≤4 s each, Content ID risk):** 01-08 trailer logo 2.8 s, 03-02.1 cast photo (CBC) 1.8 s, 03-02.2 still (THR) 1.8 s, 03-05 Chloe clip (ABC 20/20) 2.3 s, 08-19 Chloe (ABC7) 2.2 s, 13-18 Chloe (CBS, "CREDIT: WARNER BROS.") 1.8 s. All are muted and each is ≤4 s.
6. **Stock with people, hands only (S5):** 03-07 typing, 05-09 belt, 05-14 phone, 08-16 suitcase, 08-20 notebook. No faces, none presented as a named person. 02-08 is a theatre audience seen from behind and 02-10 a TV-set crew in silhouette. Removed during this review: 08-01 (two women in a lit window over "taken to a house" read as a re-enactment), 08-06 (a figure behind a barred window) and 13-16 (students could stand in for Mack). All three were replaced with people-free shots.
7. **Courtroom sketches:** artists not yet identified for credits (CBS / WNYT / CBC / AP sketches in 01-11, 07-08, 10-16, 10-18, 10-29, 10-32, 11-10..13). I will look up and credit the artists in credits.txt (brief: "credit the artist").

## B. Unverified

8. **13-09 Sarah Edmondson photo:** web image (1280x720, from "From NXIVM recruiter to whistleblower"), date unknown. It is probably a 2019-2020 interview frame, **not "today"**. Licence unknown (news/web).
9. **Web images with unknown licence (editorial/fair use):** 02-09 Hidden Third cover art (Apple Podcasts), 05-15 tweet screenshot (other users' avatars blurred), 13-09 Edmondson, 13-13.1/.2 Frank Meeink (two interview frames: one with a small "JLI" logo bottom-right, one with a documentary name strap). Commons images carry their licence in the ledger.
10. **13-02 USP Tucson:** the only clean public-domain photo is 960x475, so it will look soft at 1080p (Ken Burns 1.00→1.05). A sharper 1920 px web photo exists, licence unknown.
11. **Clip timecodes:** my notes for s11_sentenced_cbsny turned out to be about 8 s off. In the first cut, 10-32 landed on the brand images and 13-18 on the "Maxwell/Epstein" card. Both are fixed. That window, kreuk_ie and edmondson_ie were re-checked at 1 fps (0.1-0.25 s at the cut points). Hard no-go ranges are now enforced even inside hidden handles (cut_clips.py UNSAFE). Every one of the 102 clip pieces was checked at its first, middle and last frame (review/clipcheck_01..05.jpg).
12. **Script facts still marked [VERIFY]** (read as written, not re-verified by me): recording described in court filings (01), Hidden Third account (02), CBC wording (04), tweet dates (05), Mack's collateral (06), "KR / AM" reading (08), health-department date (08), Mack at the villa (09). The CUT IF UNVERIFIED "wolf in a lamb's disguise" line is not in the VO.

## C. Missing / still to build (composition stage, after "approved")

13. SFX (Freesound CC0/CC-BY: paper, low sub hit on "120 years" and "thirty-six months", camera shutter in scene_09) is not fetched yet.
14. All T/G cards (pyramid, sentence chart, waveforms, map pin, sash graphic, count-up, date stamps, quote cards, end card) are described in the slot map and still have to be built. Heavy ones will be pre-rendered to MP4 (B7).
15. NXIVM website Wayback screenshot (scene_05 in the brief): not in the slot map. 05-01 uses the "455 Karner / NXIVM Executive Success" sign (Fox) instead. Say if you want the Wayback screenshot added.
16. Scene_13 closing question ("After everything she admitted… the full fourteen?") is not spoken. **ACCEPTED AS IS by you (2026-12-07)**, and 13:2 will not be regenerated. The end card carries the comments prompt.
"""


def flags():
    sm = SM["summary"]
    auto = []
    # automatic checks
    for a in SM["assets"]:
        if a["kind"] == "C" and a["dur"] > 8.0:
            auto.append(f"{a['uid']} clip piece {a['dur']:.2f}s > 8 s")
        if a["kind"] == "P" and a["dur"] > 4.0:
            auto.append(f"{a['uid']} photo on screen {a['dur']:.1f}s (> 3-4 s still rule, B3)")
    bad = [k for k, v in CLIPS.items() if v["verify"] != "OK"] + [k for k, v in PICKS.items() if not str(v["verify"]).startswith("OK")]
    for k in bad:
        auto.append(f"{k}: media check {CLIPS.get(k, PICKS.get(k))['verify']}")
    txt = " ".join(a.get("text", "") for a in SM["assets"] if a["kind"] in "TG").lower()
    for w in ("sex cult", "convicted of sex trafficking"):
        if w in txt:
            auto.append(f"on-screen text contains '{w}'")
    L = ["# Flag list: Allison Mack", "",
         f"Slot map: {sm['slots']} slots · score 2 {sm['score2']} ({sm['pct2']}%) · score 1 {sm['score1']} · score 0 {sm['score0']} · "
         f"abstract footage {sm['abstract_s']} s ({sm['abstract_pct']}%) · runtime {tc(sm['runtime_s'])}.", "",
         "## Automatic checks", ""] + ([f"- {x}" for x in auto] or ["- none (clip pieces ≤ 8 s, media all verified 30/1 h264 yuv420p 1920x1080, no banned phrases in card text)"])
    L += ["", "Score drops after the stock picks (score 1, abstract): " + "; ".join(w for w in SM["warnings"] if "score" in w), FLAGS]
    open(os.path.join(REV, "flags.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    return auto


def checklist(auto):
    sm = SM["summary"]
    clips_ok = all(v["verify"] == "OK" for v in CLIPS.values())
    max_clip = max(a["dur"] for a in SM["assets"] if a["kind"] == "C")
    music_ok = os.path.exists(os.path.join(D, "music.json"))
    L = ["# Pre-render checklist: Allison Mack (filled in 2026-12-08)", "",
         "☑ = done · ☐ = not yet (after \"approved\") · ⚠ = done with a note", "",
         "☑ 13 VO files scene_01-13.wav, Mako voice, promote style, I approved the voice (\"voice ok\"; \"continue what voiceover we have, i reviewd its ok\")",
         "⚠ **Scene_13 ACCEPTED WITHOUT ITS CLOSING QUESTION** (\"After everything she admitted… the full fourteen?\" not spoken; 13:2 will not be regenerated; your decision 2026-12-07)",
         "☑ No [VERIFY] text read aloud; the \"CUT IF UNVERIFIED\" line is out (checked: no 'verify', 'wolf', 'lamb' in vo_words.json)",
         "☑ VO at -16 LUFS / -1.5 dBTP (all 13: -16.1 to -16.8 LUFS, -1.5 dBTP), vo_words.json done (frame-accurate, 30,490 frames)",
         "☑ Music matched by name, none of the banned tracks (music_plan.py exits on any banned title), silences placed (6 silences + scene_06 near-silence, measured on the stem)",
         f"{'☑' if clips_ok else '☐'} Every clip: channel checked, scrubbed for S1-S3, transcoded (30/1 h264 yuv420p), ≤8 s (longest piece {max_clip:.2f} s), muted (-an) · {len(CLIPS)} pieces, first/mid/last frame of each checked",
         "☑ No \"convicted of sex trafficking\" next to Mack anywhere (chyrons cropped: Access/Fox top 2/3, Forbes top 68%, CBS/WNYT/ABC7/E!/USAT bottom strap off; CBS \"CONVICTED 7 CHARGES\" range is a hard no-go)",
         "☑ No brand/symbol/scar/minor/anonymous-witness images (brand + scar + Jessica Joan + Maxwell/Epstein ranges blocked even in handles; no child photos of Mack; Nicole/Jay are text only)",
         f"☑ 4 ACT cards in the right gaps ({', '.join(c['text'] for c in SM['cards'])}), no scene_XX text on screen",
         f"⚠ slot_map ≥80% score 2 ({sm['pct2']}%), no 0s ({sm['score0']}), abstract {sm['abstract_pct']}%: **contact sheets waiting for your approval**",
         "☐ Repo is private, no YouTube URL / yt-dlp in the workflow (after \"approved\")",
         "☐ Workflow is ONE job, timeout 345, release upload before QC (after \"approved\")",
         "☐ Test renders OK and estimate ≤300 min (after \"approved\")",
         "☐ credits.txt written (after the render)",
         "", f"Automatic flag checks: {len(auto)} issue(s). See flags.md for the 16 manual flags (A: S1-S7, B: unverified, C: still to build)."]
    open(os.path.join(REV, "checklist.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    os.makedirs(REV, exist_ok=True)
    t = ledger()
    a = flags()
    checklist(a)
    print("music titles in ledger:", t)
    print("auto flags:", a)
