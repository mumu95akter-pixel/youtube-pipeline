# Slot spec for Allison Mack (B1). One line per beat:  id | assets | what the viewer must SEE | score
# assets, " + " between pieces (time split evenly unless "@sec" is given):
#   C <window key> a-b    clip, source seconds [a, b) from the reviewed contact sheet (usable column only)
#   T <id>: <text>        our own text/quote card (Remotion, GSAP)
#   G <id>: <desc>        our own motion graphic (pre-rendered to MP4 where heavy, B7)
#   S <query>             stock video (Pexels/Pixabay), PENDING pick by frames
#   P <query>             real photo (Commons / news agency), PENDING pick by frames
#   =                     the previous slot's asset continues (text/graphic changes on this beat)
# score: 2 literal, 1 related, 0 unrelated
SPEC = r"""
01-01 | C s09_mexico_cbs 5.6-11.6 | Keith Raniere, the leader (CBS photo card, chyron cropped) | 2
01-02 | C s10_plea_ap 0-5 | Mack in the press crush outside court (not yet named) | 2
01-03 | G wave01: generic animated waveform with "Recording described in court filings" | the recording (no real voice) | 2
01-04 | = | waveform, caption line "marked with a symbol" | 2
01-05 | = | waveform, caption "positioned / filmed" | 2
01-06 | = | waveform, caption "ask for it" | 2
01-07 | C s11_sentenced_cbsny 57-60 | Mack arriving at court, June 2021 | 2
01-08 | C s01_s03_trailer_wb 54-58 | SMALLVILLE logo (≤4 s, muted) | 2
01-09 | C s09_court_global 1-6 | Mack walking into court, 2018 + name "ALLISON MACK" | 2
01-10 | C s11_bronfman_access 15-18 | U.S. Courthouse, Brooklyn + "June 30, 2021" | 2
01-11 | C s11_sentenced_cbsny 33-35.9 + C s11_sentenced_wnyt 58-62 | courtroom sketches of Mack at sentencing | 2
01-12 | T guide01: "Sentencing guidelines: 14–17½ years" | the number | 2
01-13 | C s11_sentenced_wnyt 145-150 | courtroom sketch: judge and court | 2
01-14 | T quote01: "In the language of DOS, you were a slave as well as a master." — Sentencing statement, Judge Nicholas Garaufis, June 2021 | the judge's line, dry | 2
01-15 | = | quote card: "slave" and "master" light up | 2
01-16 | G dots01: dots joining one by one into a hidden group | recruiting women into a secret group | 2
01-17 | G file01: locked file "collateral", arrow up to one node at the top | secrets as insurance, steered to the top | 2
01-18 | C s10_plea_fox 9-12 | Mack with her lawyer, plea day (captions cropped) | 2
01-19 | C s10_plea_fox 26-28 | Mack close-up | 2
01-20 | T sm01: "SLAVE · or · MASTER" | the question | 2
01-21 | C s09_mexico_cbs 9.8-12.6 | Raniere ("him"), chyron cropped | 2
01-22 | T yrs01: "14 years? · 3 years?" | the question | 2
01-23 | T ident01: SENPAI ident (Amuse) | channel ident | 2
01-24 | = | channel ident | 2
01-25 | S vintage television studio camera lens close up | "what it feels like to be watched" (no child) | 1
02-01 | T born01: "Born July 29, 1982" | the date | 2
02-02 | S opera house stage empty | father an opera singer, West Germany (+ "West Germany") | 2
02-03 | S Long Beach California aerial | Long Beach | 2
02-04 | S vintage magazine print advertisements | print ads | 1
02-05 | S Hollywood Los Angeles skyline | commercials, acting school in LA | 2
02-06 | S empty casting room chairs | an empty casting room | 2
02-07 | S audition room single chair spotlight | walk into a room and be picked | 2
02-08 | S theater audience applause | being liked | 1
02-09 | P The Hidden Third podcast cover art | the podcast, named on screen | 2
02-10 | S empty television studio set lights | a TV set (objects only) | 2
02-11 | T claim01: "Her account (The Hidden Third, 2025). She didn't name the show or the people." | attribution, no faces | 2
02-12 | S closed office door hallway | called in | 1
02-13 | S film set trailers parked | trailers on a set | 2
02-14 | = | card: "didn't name the show or the people" | 2
02-15 | S empty theater seats dark | the lesson | 1
02-16 | T att01: "Attention = work · Attention = danger" | the lesson | 2
02-17 | C s10_plea_fox 60-64 | first adult photo of Mack (red carpet) | 2
02-18 | = | same photo, slow push | 2
03-01 | T date0301: "October 2001 · The WB" | the date | 2
03-02 | C s04_kreuk_cbc_recap 11.3-14 + C s09_arrest_thr 2-5 | Smallville cast photo; Mack + Kreuk still | 2
03-03 | S vintage comic books stack | "before he became Superman" | 1
03-04 | T sv01: "SMALLVILLE · 2001–2011" | the show | 2
03-05 | C s08_2020_abc 89.4-92 + T chloe01: "Chloe Sullivan — created for the show" | Mack as Chloe | 2
03-06 | S student newspaper office desk | the school paper | 1
03-07 | S typewriter typing close up | asking the questions | 1
03-08 | C s03_comiccon_tvweb 2-4 | Mack laughing at Comic-Con | 2
03-09 | C s03_comiccon_latimes 0-3 + T sv02: "9 seasons · back for the 2011 finale" | Mack 2008 + the numbers | 2
03-10 | C s03_comiccon_latimes 10-16 | Mack in her twenties, famous | 2
03-11 | S newspaper office vintage | "the job her character had" | 1
03-12 | S newspaper printing press | exposing secrets | 2
03-13 | C s09_arrest_thr 9-12 | Mack (photo) | 2
03-14 | P New York Times building | a newspaper | 2
04-01 | C s04_kreuk_ie 64-68 | Mack + Kreuk at the CW | 2
04-02 | C s04_kreuk_cbc_recap 40-44 | Kreuk + Mack (badge cropped) + "Kristin Kreuk · Lana Lang" | 2
04-03 | C s04_kreuk_cbc_recap 5.5-9.4 | Mack photo (lower third cropped) | 2
04-04 | C s04_kreuk_denial 34-38 | two young women at the CW | 2
04-05 | C s04_kreuk_cbc_recap 45-50 | the two of them | 2
04-06 | S Albany New York aerial | upstate New York (+ "upstate New York") | 2
04-07 | S cabin retreat in woods | a weekend away | 1
04-08 | T tell01: "Okay, if you think I'll like it, I'll do it." (her telling) | her answer | 2
04-09 | G stamp01: "2006 · JNESS · NXIVM" date stamp | the year | 2
04-10 | = | "JNESS" | 2
04-11 | = | "NXIVM" | 2
04-12 | C s04_kreuk_denial 20.2-25.8 | Kristin Kreuk | 2
04-13 | C s04_kreuk_ie 52-56 | Kreuk statement: "never experienced any illegal… activity" | 2
04-14 | T kreuk01: "Kristin Kreuk has never been charged with any crime." | the fact | 2
04-15 | C s11_released_forbes 49-55 | Mack (event photo) | 2
05-01 | C s10_plea_fox 69-72 | NXIVM sign | 2
05-02 | P Albany New York skyline + T found01: "Founded 1998 · near Albany, NY" | Albany + the date | 2
05-03 | = | "New York" | 2
05-04 | C s09_mexico_cbs 12.6-15.05 + C s11_nsalzman_cbsny 6-9 | Raniere; Nancy Salzman (+ name cards) | 2
05-05 | C s11_released_forbes 217-223 | NXIVM sign: "Executive Success Programs" | 2
05-06 | G count01: "≈16,000 people" count-up (The New York Times) | the number | 2
05-07 | C s10_120y_wnyt 62-65 | Raniere close-up | 2
05-08 | C s10_120y_wnyt 66-68 + T vang01: "Vanguard" | Raniere + his title | 2
05-09 | G sash01: drawn sash colours by rank + S martial arts belts close up | sashes like belts | 2
05-10 | T bow01: "They bowed." | the ritual | 2
05-11 | = | "They thanked him." | 2
05-12 | G funnel01: dots: pay for courses, bring in people | moving up | 2
05-13 | C s05_watson_access 3.6-6 | Mack (bottom third cropped) | 2
05-14 | S typing on smartphone social media | pitching online | 1
05-15 | P Allison Mack tweet Emma Watson screenshot archived | the tweet (other handles blurred) | 2
05-16 | C s05_watson_access 33-38 | Emma Watson (brief) | 2
05-17 | T watson01: "No public reply." | no reply | 2
05-18 | C s05_watson_access 6-12 | Mack, TV actress | 2
05-19 | C s09_mexico_cbs 15.05-18.0 | Raniere (CBS photo card) | 2
05-20 | C s09_arrest_thr 36-42 | Mack photos | 1
06-01 | G pyr: DOS pyramid sequence (pre-rendered, dark) — "Late 2015" | the date | 2
06-02 | = | a small hidden circle inside the big NXIVM circle | 2
06-03 | = | "most members didn't know" | 2
06-04 | = | "DOS" | 2
06-05 | = | the Latin words | 2
06-06 | = | "Lord/Master of the Obedient Female Companions" (DOJ) | 2
06-07 | = | "The Vow" | 2
06-08 | = | the pyramid shape | 2
06-09 | = | bottom row: "slaves" | 2
06-10 | = | above them: "masters" | 2
06-11 | = | the pyramid grows downward | 2
06-12 | = | the top, empty | 2
06-13 | = | one silhouette at the top | 2
06-14 | = | silhouette becomes Raniere's photo | 2
06-15 | = | every other node is a woman | 2
06-16 | = | "women only. no men involved." | 2
06-17 | = | locked file: "collateral" | 2
06-18 | = | file items: damaging secrets | 2
06-19 | = | items: money, property, explicit photos (words only) | 2
06-20 | = | "the idea was simple" | 2
06-21 | = | files open if you leave | 2
06-22 | = | the row right under Raniere | 2
06-23 | = | "first-line masters" | 2
06-24 | = | Mack's photo lights up in that row | 2
06-25 | T quote02: the judge's line, "a slave" lit | first half of the sentence | 2
06-26 | G pyr2: Mack's node: under Raniere AND above her own slaves | both at once | 2
06-27 | = | Mack's own locked file | 2
06-28 | T leash01: "Holding the leash — or wearing it?" | the question | 2
06-29 | T both01: "Both." | the answer | 2
06-30 | C s09_court_global 6-10 | Mack walking into court | 1
07-01 | C s10_plea_access 31.5-37 | Mack outside court, plea (top 2/3) + "under oath" | 2
07-02 | G time01: timeline "late 2015 → mid-2017" | the period | 2
07-03 | T doj01: plea/DOJ text, the line highlighted: recruited women into DOS | court text | 2
07-04 | = | highlighted: "a women's empowerment group" | 2
07-05 | = | highlighted: Raniere "not involved" | 2
07-06 | = | highlighted: not told what was expected | 2
07-07 | = | highlighted: "took their collateral" | 2
07-08 | C s10_verdict_cbc 4-8 | courtroom sketch | 2
07-09 | T judge01: judge's statement, list appears line by line: explicit video (word only), card authorizations | the list | 2
07-10 | = | letters falsely accusing a family member | 2
07-11 | = | rights to a family heirloom | 2
07-12 | = | "released if she walked away" | 2
07-13 | T assign01: "The assignments" | heading | 1
07-14 | T judge02: judge's statement: sleep and food deprivation, cut off, unpaid work | court text | 2
07-15 | = | "extreme sleep and food deprivation" | 2
07-16 | = | "cut off from places and people" | 2
07-17 | = | "unpaid work, often for Mack" | 2
07-18 | G arrow01: an arrow climbing the pyramid | pointed in one direction | 2
07-19 | C s09_mexico_cbs 16.5-18.1 | Raniere | 2
07-20 | T nicole01: "A woman identified in court only as “Nicole”" (text only) | Nicole, anonymous | 2
07-21 | = | "recruited with the promise it would help her" | 2
07-22 | = | "sent to Raniere" | 2
07-23 | T jay01: "Another woman, called “Jay” in court" (text only) | Jay, anonymous | 2
07-24 | = | her testimony, one line | 2
07-25 | C s10_plea_fox 0-4 | Mack close-up, plea day 2019 | 2
07-26 | S closed door dark hallway | behind closed doors | 1
07-27 | S house exterior at night + T date0727: "March 2017" | a house, at night | 1
07-28 | S cracked glass slow motion | broke the group open | 1
08-01 | S suburban house at night closed front door | a house near Albany (door stays closed) | 2
08-02 | C s08_edmondson_ie 19-24 | Sarah Edmondson + name card | 2
08-03 | T tat01: "Told: a small tattoo. A symbol of sisterhood." | what she was told | 2
08-04 | = | "It wasn't a tattoo." | 2
08-05 | T doj02: DOJ text: "a doctor used a cauterizing device" (words only) | the fact, no image | 2
08-06 | S window light at night dark house | (nothing shown) | 1
08-07 | T doj03: "— according to the U.S. Department of Justice" | the source | 2
08-08 | C s08_edmondson_ie 47.6-51.4 | Edmondson + "she wept the whole time" (NYT) | 2
08-09 | T sym01: "The symbol is not shown in this video." | text only | 2
08-10 | T sym02: "It contained Raniere's initials (prosecutors)." | text only | 2
08-11 | = | "…and Mack's, former members said." | 2
08-12 | S rain on dark window | (nothing shown) | 1
08-13 | = | | 1
08-14 | C s08_edmondson_ie 23.4-26.2 | Edmondson | 2
08-15 | C s08_edmondson_ie 51.45-54.2 + C s08_edmondson_ie 26.2-28.0 | Edmondson | 2
08-16 | S packing suitcase | planning their way out | 1
08-17 | P New York State Department of Health Corning Tower Albany | the health department | 2
08-18 | T health01: "Declined to act." | the response | 2
08-19 | C s12_silence_abc7 36-39 | Mack as Chloe Sullivan | 2
08-20 | S reporter writing in notebook | a reporter | 1
09-01 | T nyt01: "Inside a Secretive Group Where Women Are Branded" — The New York Times, Oct. 17, 2017 (our own type, attributed) | the headline | 2
09-02 | = | | 2
09-03 | = | | 2
09-04 | C s13_married_e 20-26 | Mack with photographers | 2
09-05 | C s11_released_usat 28-32 | Mack, 2019 | 2
09-06 | C s09_arrest_thr 20-24 | US Attorney quote card (indictment) | 2
09-07 | G map01: map pin, Mexico | Mexico | 2
09-08 | S Puerto Vallarta aerial | Puerto Vallarta | 2
09-09 | T date0909: "March 25, 2018" | the date | 2
09-10 | C s08_2020_abc 18-24 | Mexican federal police car | 2
09-11 | C s09_arrest_thr 25-28.9 + T charge0911: "Keith Raniere, charged: sex trafficking · sex trafficking conspiracy · forced labor conspiracy" | Mack photo, then Raniere's charges (Donoghue quote card trimmed off) | 2
09-12 | T date0912: "April 20, 2018" | the date | 2
09-13 | C s09_court_global 28-31 | Mack at court, April 2018 (arrest era) | 2
09-14 | T chg01: "Charged: sex trafficking · sex trafficking conspiracy · forced labor conspiracy" | the charges (CHARGED) | 2
09-15 | T min01: "If convicted: at least 15 years" | the stakes | 2
09-16 | C s09_court_global 11-15 + T bond01: "$5,000,000 bond" | court + bond | 2
09-17 | S California suburban house | house arrest, parents' home | 1
09-18 | C s09_court_global 16-19 | Mack | 1
09-19 | C s10_plea_access 38-43 | Mack outside court | 1
09-20 | C s09_court_global 22-26 | Mack | 1
10-01 | C s10_plea_ap 6-12 + T date1001: "April 8, 2019" | plea day | 2
10-02 | C s10_plea_fox 13-17 | Mack at court, plea day | 2
10-03 | T plea01: "Pleaded guilty: racketeering · racketeering conspiracy" | the plea (S1) | 2
10-04 | = | "underlying: extortion · forced labor" | 2
10-05 | C s10_plea_access 44-47 | Mack outside court | 1
10-06 | T wrong01: "“I was wrong.”" | her words | 2
10-07 | C s10_plea_fox 29-33 | Mack close-up | 1
10-08 | C s07_trial_time 5-9 | US Attorney Donoghue | 1
10-09 | G wave02: waveform callback with "Recording played to the jury" | the recording | 2
10-10 | = | | 2
10-11 | = | "Mack · Raniere" labels | 2
10-12 | = | caption "positioned" | 2
10-13 | = | caption "filmed: more collateral" | 2
10-14 | = | caption "ask for it" | 2
10-15 | C s11_bronfman_access 54-59 | trial exhibit box | 2
10-16 | C s10_verdict_cbc 26-32 | courtroom sketch, the trial | 2
10-17 | = | | 2
10-18 | C s10_plea_ap 23-28 | sketch: Raniere at the defence table | 2
10-19 | T pros01: "significant, detailed and highly corroborated information" — prosecutors | the quote | 2
10-20 | = | | 2
10-21 | C s07_trial_time 20-23 | prosecutors (Donoghue) | 1
10-22 | C s11_released_usat 33-36 | Mack | 1
10-23 | T never01: "Never called to testify." | the fact | 2
10-24 | C s07_trial_time 24-30 + T date1024: "June 19, 2019 · guilty on every count" | verdict day | 2
10-25 | T conv01: Raniere convicted: racketeering · sex trafficking · forced labor conspiracy · wire fraud conspiracy | the counts (Raniere) | 2
10-26 | T minor01: text only: "…the sexual exploitation of a 15-year-old girl (court record)" | text only | 2
10-27 | = | | 2
10-28 | T date1028: "October 27, 2020" | the date (music out) | 2
10-29 | C s01_cbsny_sentencing 30-33 + C s11_sentenced_cbsny 65-67.6 | "120 YEARS" sketch | 2
10-30 | G pyr3: the pyramid callback, top node sealed | never gets out | 2
10-31 | C s11_released_forbes 12-16 | Mack at court | 2
10-32 | C s11_sentenced_cbsny 92.2-94.9 + C s11_sentenced_wnyt 106-110 | judge sketch "ESSENTIAL ACCOMPLICE" + courtroom sketch | 2
11-01 | C s11_sentenced_cbsny 60.2-63 + T date1101: "June 30, 2021" | sentencing day | 2
11-02 | G chart01: sentence chart: guideline band 168–210 months | the guidelines | 2
11-03 | = | "168–210 months" | 2
11-04 | = | "14–17½ years" | 2
11-05 | T letter01: her letter to the judge (our own card) | the letter | 2
11-06 | = | "I threw myself into the teachings…" | 2
11-07 | = | "biggest mistake and regret of my life" | 2
11-08 | = | "…from the bottom of my heart, I am so sorry" | 2
11-09 | = | | 2
11-10 | C s11_sentenced_wnyt 114-118 | judge card: "You abused your position of power and celebrity." | 2
11-11 | C s11_sentenced_wnyt 118-124 | judge card: "…an essential accomplice." | 2
11-12 | = | | 2
11-13 | C s11_sentenced_wnyt 124-128 | judge card: remorse and contrition | 2
11-14 | T m36: "36 MONTHS" | the sentence | 2
11-15 | T terms01: "plus 3 years supervised release" | the terms | 2
11-16 | = | "1,000 hours community service · $20,000 fine" | 2
11-17 | G chart02: chart: Mack 36 vs the band | compare | 2
11-18 | C s11_bronfman_access 0-6 + G chart03: bar "Clare Bronfman 81" | Clare Bronfman; chart bar 81 | 2
11-19 | C s11_nsalzman_cbsny 12-18 + G chart04: bar "Nancy Salzman 42" | Nancy Salzman; chart bar 42 | 2
11-20 | G chart05: "Lauren Salzman 0" (name only) | Lauren Salzman: name only, bar 0 | 2
11-21 | T date1121: "September 13, 2021" | the date | 2
11-22 | P FCI Dublin federal prison California + P FCI Dublin aerial | the prison (sign, then aerial) | 2
11-23 | T rel01: "Released: July 3, 2023" | the date | 2
11-24 | T rel02: "1 year, 9 months" | the time served | 2
11-25 | C s11_released_usat 37-41 | Mack | 1
11-26 | C s10_120y_wnyt 68-76 | Raniere | 1
11-27 | T sm02: "SLAVE · or · MASTER" (callback) | the question | 2
11-28 | C s11_released_forbes 20-23 | Mack | 1
12-01 | C s11_released_forbes 136-141 | Mack | 1
12-02 | C s12_silence_abc7 7.8-12.2 | Mack, 2025 | 2
12-03 | C s04_kreuk_cbc_recap 22-27 | CBC "Allison After NXIVM" cover art | 2
12-04 | T q00: "She didn't play the victim." | kinetic text | 2
12-05 | T q01: "“I don't see myself as innocent.”" | her words | 2
12-06 | T q02: "not kind · aggressive · abusive" | her words | 2
12-07 | T q03: "“a power tool”" | her words | 2
12-08 | C s03_comiccon_latimes 20-28 | Mack, Smallville years | 2
12-09 | = | | 2
12-10 | T q04: "“very effective in moving Keith's vision forward”" | her words | 2
12-11 | C s11_released_forbes 0-5 | Mack | 1
12-12 | T q05: "“I was excited by the power that I felt…”" | her words | 2
12-13 | = | | 2
12-14 | T master01: "The master." | label | 2
12-15 | C s11_released_forbes 142-145 | Mack | 1
12-16 | S staircase steps slow walk | slowly, one step at a time | 1
12-17 | T q06: "“a very stereotypical grooming process”" | her words | 2
12-18 | T slave01: "The slave." | label | 2
12-19 | C s11_released_forbes 146-150 | Mack | 1
12-20 | = | | 1
12-21 | C s01_cbsny_sentencing 36-39 | Mack at court | 1
12-22 | T quote03: the judge's line (callback card) | the quote | 2
12-23 | = | "Both things are true." | 2
13-01 | T now01: "Where are they now" | heading | 2
13-02 | P United States Penitentiary Tucson | federal prison, Arizona | 2
13-03 | C s09_mexico_cbs 6.0-9.0 | Raniere | 2
13-04 | T app01: "Oct 2025 · Court of Appeals: 'no merit'" | the ruling | 2
13-05 | = | | 2
13-06 | S Supreme Court building Washington + T date1306: "October 5, 2026" | the Supreme Court | 2
13-07 | = | | 2
13-08 | C s04_kreuk_ie 28.8-31.6 + C s10_120y_wnyt 72.4-75 | Raniere (IE interview, then WNYT close-up; IE scar shot starts at 32.0, never reached incl. handles) | 2
13-09 | P Sarah Edmondson | Edmondson (CBC photo, May 2018; caption "Sarah Edmondson, 2018") | 2
13-10 | S podcast microphone studio | speaking publicly | 1
13-11 | C s13_married_e 6-9 | Mack, 44 | 2
13-12 | C s13_married_e 10-14 + T wed01: "Married · June 2025" | the marriage | 2
13-13 | P Frank Meeink | Frank Meeink | 2
13-14 | P Frank Meeink documentary | Frank Meeink (second real photo, B3) | 2
13-15 | T joined01: "Two people defined by the worst thing they joined." | the line | 1
13-16 | S university library studying | studying social work | 1
13-17 | T shake01: "…" small title | turn | 1
13-18 | C s11_sentenced_cbsny 95.1-97.2 | Chloe Sullivan (callback) | 2
13-19 | C s03_comiccon_latimes 40-45 | Mack, Smallville years | 2
13-20 | C s11_released_forbes 151-155 | Mack | 2
13-21 | S stack of newspapers | the reporter / the truth out | 1
13-22 | C s13_married_e 16-18.2 | Mack with her lawyer, 2018 | 2
13-23 | T enough01: "Was three years enough?" | the question | 2
13-24 | T end01: end card SENPAI with comments prompt | end card | 2
13-25 | = | | 2
13-26 | = | | 2
13-27 | = | fade to black (8 s) | 2
"""
