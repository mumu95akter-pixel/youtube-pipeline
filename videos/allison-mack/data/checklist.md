# Pre-render checklist: Allison Mack (filled in 2026-12-08)

☑ = done · ☐ = not yet (after "approved") · ⚠ = done with a note

☑ 13 VO files scene_01-13.wav, Mako voice, promote style, I approved the voice ("voice ok"; "continue what voiceover we have, i reviewd its ok")
⚠ **Scene_13 ACCEPTED WITHOUT ITS CLOSING QUESTION** ("After everything she admitted… the full fourteen?" not spoken; 13:2 will not be regenerated; your decision 2026-12-07)
☑ No [VERIFY] text read aloud; the "CUT IF UNVERIFIED" line is out (checked: no 'verify', 'wolf', 'lamb' in vo_words.json)
☑ VO at -16 LUFS / -1.5 dBTP (all 13: -16.1 to -16.8 LUFS, -1.5 dBTP), vo_words.json done (frame-accurate, 30,490 frames)
☑ Music matched by name, none of the banned tracks (music_plan.py exits on any banned title), silences placed (6 silences + scene_06 near-silence, measured on the stem)
☑ Every clip: channel checked, scrubbed for S1-S3, transcoded (30/1 h264 yuv420p), ≤8 s (longest piece 7.20 s), muted (-an) · 102 pieces, first/mid/last frame of each checked
☑ No "convicted of sex trafficking" next to Mack anywhere (chyrons cropped: Access/Fox top 2/3, Forbes top 68%, CBS/WNYT/ABC7/E!/USAT bottom strap off; CBS "CONVICTED 7 CHARGES" range is a hard no-go)
☑ No brand/symbol/scar/minor/anonymous-witness images (brand + scar + Jessica Joan + Maxwell/Epstein ranges blocked even in handles; no child photos of Mack; Nicole/Jay are text only)
☑ 4 ACT cards in the right gaps (ACT 1 · THE ACTRESS, ACT 2 · THE STUDENT, ACT 3 · THE MASTER, ACT 4 · THE WITNESS), no scene_XX text on screen
⚠ slot_map ≥80% score 2 (82.7%), no 0s (0), abstract 9.6%: **contact sheets waiting for your approval**
☐ Repo is private, no YouTube URL / yt-dlp in the workflow (after "approved")
☐ Workflow is ONE job, timeout 345, release upload before QC (after "approved")
☐ Test renders OK and estimate ≤300 min (after "approved")
☐ credits.txt written (after the render)

Automatic flag checks: 1 issue(s). See flags.md for the 16 manual flags (A: S1-S7, B: unverified, C: still to build).
