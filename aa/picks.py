"""Hand-picked images after visual S1-S5 review of every candidate sheet. key -> role -> (index, crop box in fractions x0,y0,x1,y1 or None, note).
Crops are head-and-shoulders (S1) and cut sponsor walls / other people out (S3)."""
PK = {
 "02_vanessa_del_rio": {"then": (3, (0, 0, 1, .75), "1970s b&w headshot; crop above the signature shirt"), "now": (15, None, "later portrait with rose"),
                        "obj:taschen": (11, None, "Taschen book box"), "obj:soulmen": (16, None, "Soul Men cover")},
 "03_seka": {"then": (6, (.1, 0, .9, 1), "1970s portrait"), "now": (3, (.5, 0, 1, 1), "later event; crop the man out"), "obj:inside_seka": (11, None, "2013 autobiography cover (NOT the VHS)")},
 "04_annie_sprinkle": {"then": (3, (.15, 0, .85, .42), "80s portrait, head-only crop (neckline) BORDERLINE"), "now": (17, (0, .18, .5, 1), "UC Davis talk frame, crop out title text"),
                       "obj:documenta": (20, None, "documenta 14 Kassel gallery")},
 "05_veronica_hart": {"then": (4, (.1, 0, .9, .45), "late-70s b&w, head-only crop"), "now": (0, (0, 0, 1, .62), "2014 Commons, crop above neckline")},
}
# --- v1 build: remaining people (keys are the candidate-search keys; scene numbers inside keys are the OLD v2 numbering, match by name) ---
PK.update({
 "06_sharon_mitchell": {"then": (0, (0, 0, 1, .8), "earlier portrait"), "now": (5, (.2, 0, .8, 1), "Dr. Sharon Mitchell portrait")},
 "07_nina_hartley": {"then": (3, (.12, 0, .88, .62), "80s portrait, head-only crop BORDERLINE (sheer top cropped out)"), "now": (9, (0, 0, 1, .8), "IMDb headshot, turtleneck")},
 "08_ginger_lynn": {"then": (4, (0, 0, 1, .7), "b&w 80s portrait"), "now": (8, (0, 0, 1, .6), "later headshot, plain backdrop")},
 "09_amber_lynn": {"then": (9, (.1, 0, .9, 1), "80s TV interview frame"), "now": (11, (0, 0, 1, .6), "recent, hat")},
 "10_christy_canyon": {"then": (4, (0, 0, 1, .75), "80s portrait"), "now": (13, (.15, 0, .85, 1), "later event photo")},
 "11_savanna_samson": {"then": (3, (0, 0, 1, .5), "2000s event, hat"), "now": (13, (.1, 0, .9, 1), "winemaker photo with glass (as Natalie Oliveros)")},
 "13_julia_ann": {"then": (7, (0, 0, 1, .75), "1990s photo"), "now": (9, (0, 0, 1, .75), "recent headshot")},
 "14_janine_lindemulder": {"then": (7, (.1, 0, .9, .45), "working-years event (S4), head crop")},
 "15_chasey_lain": {"then": (8, (0, 0, 1, .75), "90s headshot (S4)")},
 "16_lisa_ann": {"then": (0, (.1, 0, .9, .42), "2014 Commons portrait, head crop"), "now": (21, (0, 0, 1, .7), "Super Bowl 50 radio row, microphone")},
 "17_brandi_love": {"then": (0, (.12, 0, .78, .85), "2012 event, head crop"), "now": (14, (.52, 0, 1, 1), "2021 event (right half only; other person cropped out)")},
 "18_asia_carrera": {"then": (2, (0, 0, 1, .8), "90s headshot"), "now": (1, (0, 0, 1, .8), "2024 law-school graduation (small source, upscaled)")},
 "19_jenna_jameson": {"then": (1, (.2, 0, .8, .5), "2004 book signing, head crop"), "now": (12, (.2, 0, .8, 1), "2023 interview frame")},
 "20_jessica_drake": {"then": (9, (.2, 0, .8, 1), "2000s event"), "now": (13, (.1, 0, .9, 1), "press conference, glasses")},
 "21_silvia_saint": {"then": (9, (0, 0, 1, .55), "working-years portrait (S4), head crop")},
 "23_aria_giovanni": {"then": (17, (.25, 0, .95, 1), "2005 event, profile"), "now": (14, (.1, 0, .9, .45), "2024 photo, head crop")},
 "24_briana_banks": {"then": (3, (0, 0, 1, .6), "2000s headshot"), "now": (10, (.2, 0, .8, .55), "2020 interview frame, head crop")},
 "25_stormy_daniels": {"then": (1, (.3, 0, .7, .24), "2000s red carpet, head-only crop; backdrop text cut (small)"), "now": (15, (.1, 0, .9, 1), "2024 documentary interview frame"), "obj:stormy_doc": (10, None, "Stormy (2024) key art")},
 "26_mary_carey": {"then": (2, (.25, 0, .75, .8), "2003 candidacy announcement"), "now": (15, (.2, 0, .8, .75), "later event photo")},
 "27_joanna_angel": {"then": (0, (.15, .02, .85, .5), "2017 Commons, head crop, BACKDROP BLUR REQUIRED (S3)"), "now": (14, (0, 0, 1, .6), "headshot, black turtleneck")},
 "28_sunny_leone": {"then": (7, (0, 0, 1, .55), "2000s headshot, head crop"), "now": (8, None, "recent photo, white shirt"), "obj:splitsvilla": (19, None, "Splitsvilla promo")},
 "29_belladonna": {"then": (9, (0, 0, 1, .65), "2000s portrait"), "now": (11, (0, 0, 1, .7), "later IMDb portrait"), "obj:ladies_house": (13, None, "The Ladies of the House poster")},
 "30_aurora_snow": {"then": (0, (0, 0, 1, .55), "2003 Commons, head crop"), "now": (18, (.1, 0, .75, .65), "later photo")},
 "31_nikki_benz": {"then": (7, (0, 0, 1, .7), "Wikipedia portrait"), "now": (11, None, "recent selfie")},
 "32_jenna_haze": {"then": (11, None, "2000s portrait")},
 "33_angela_white": {"then": (6, (0, 0, 1, .8), "portrait, turtleneck (era: later than 2003, flagged)"), "now": (5, (0, 0, 1, .75), "holding her university diploma")},
 "34_alexis_texas": {"then": (0, (0, 0, 1, .5), "IMDb, head crop"), "now": (8, (.1, 0, .9, 1), "podcast mic")},
 
 "35_kayden_kross": {"then": (1, (0, 0, 1, .75), "IMDb, 2000s"), "now": (3, (0, 0, 1, .7), "later headshot")},
 "36_chanel_preston": {"then": (11, (0, 0, 1, .6), "2010s headshot"), "now": (7, (0, 0, 1, .8), "recent photo")},
 "37_asa_akira": {"then": (5, (0, 0, 1, .6), "2012 Commons"), "now": (7, None, "Insatiable book signing")},
 "38_stoya": {"then": (13, None, "late-2000s portrait"), "now": (3, (.2, 0, .8, .62), "portrait, grey suit (Trieste photo dropped: Serbian film is narration-only)")},
 "40_bree_olson": {"then": (6, (0, 0, 1, .55), "2000s event, head crop"), "now": (3, (.15, 0, .85, 1), "recent interview frame (b&w)")},
 "41_riley_steele": {"then": (2, (.33, .05, .67, .2), "Piranha 3D premiere, head-only crop (watermark + neckline cut)"), "now": (8, (0, 0, 1, .65), "later photo, turtleneck")},
 "42_sasha_grey": {"then": (10, (.35, 0, .85, 1), "film premiere (2019, era flagged)"), "now": (5, (.25, 0, .75, 1), "TwitchCon")},
 "43_tori_black": {"then": (9, (0, 0, 1, .7), "working-years IMDb (S4)")},
 "44_tasha_reign": {"then": (3, (0, 0, 1, .75), "2014 Commons"), "now": (11, (.3, 0, .75, 1), "TV news studio")},
 "45_dani_daniels": {"then": (0, (0, 0, 1, .55), "2016 Commons, head crop"), "now": (17, (.15, 0, .85, .85), "recent neutral portrait (no painting: narration-only)")},
 "45_riley_reid": {"then": (7, (.2, 0, .8, .4), "red carpet, head crop"), "now": (19, (0, 0, 1, .75), "recent headshot")},
 "46_adriana_chechik": {"then": (11, None, "studio portrait"), "now": (20, (.2, 0, .8, 1), "streaming setup")},
 "48_mia_malkova": {"then": (2, (0, 0, 1, .7), "2016 Commons cropped"), "now": (20, (0, 0, 1, .7), "neutral recent photo (no Twitch: narration-only)")},
 "49_mia_khalifa": {"then": (1, (.15, 0, .85, .6), "2019 Commons podcast (2014-era not available)"), "now": (4, (.2, 0, .85, 1), "recent interview frame")},
 "50_abella_danger": {"then": (17, (0, 0, 1, .6), "portrait"), "now": (22, (.25, 0, .8, 1), "Miami Hurricanes game, jersey")},
 "51_lana_rhoades": {"then": (0, (0, 0, 1, .55), "2017 Commons, head-only crop"), "now": (16, (.3, 0, .85, 1), "podcast frame, Harvard tee")},
})
# REJECTED on review (never downloaded at full size): AI-generated (stablediffusion watermark) 13_julia_ann 10/12, 31_nikki_benz 10, 45_riley_reid 8/9/12, 49_mia_khalifa 8-12,
# 51_lana_rhoades 5-7; adult-brand backdrops 08_ginger_lynn 1/7, 14_janine 1, 27_joanna 12, 30_aurora 2, 40_bree 8; child visible 09_amber_lynn 12;
# wrong person: most of 12_heather_hunter, 22_tera_patrick, 26_mary_carey (Mariah Carey), 42_tori_black 1-5 (Tori Spelling), 35_teagan 0-5.
PK.update({
 "x12_heather_hunter": {"then": (8, (.2, 0, .8, 1), "90s portrait"), "now": (11, None, "recent selfie"), "obj:double_h": (0, None, "Double H: The Unexpected (2005 album cover)")},
 "x22_tera_patrick": {"then": (2, (.15, 0, .85, .35), "2009 Commons, head-only crop"), "obj:blades": (4, None, "Blades of Glory poster")},   # no recent public photo -> NOW = book/poster
 "x32_jenna_haze": {"now": (0, (0, 0, 1, .75), "later portrait (date unknown, flagged)")},
 "x42_sasha_grey": {"then": (3, (.2, 0, .8, 1), "red-carpet portrait")},
})
PK["42_sasha_grey"].pop("then")
# --- objects / posters / places (all viewed; S1: no bikini/suggestive posters -> Piranha teeth poster, Inherent Vice minimal poster) ---
OBJ = {
 "03_chicago": 2, "05_boogie_nights": 3, "05_magnolia": 3, "08_young_guns2": 1, "08_devils_rejects": 1, "08_31": 0, "08_rob_zombie": 0,
 "09_kominsky": 2, "09_michael_douglas": (0, (.45, 0, 1, 1)), "10_siriusxm": 10, "14_enema": 5, "14_private_parts": 0, "14_howard_stern": 1,
 "16_siriusxm_fantasy": 0, "17_tpusa": 7, "18_st_marys": 0, "21_kyjov": 1, "21_brno": 0, "23_james_gunn": 8, "23_nathan_fillion": (0, (.55, 0, 1, 1)),
 "23_john5": 2, "26_celeb_rehab": 1, "26_recall_ballot": 0, "27_rutgers": 4, "28_bigg_boss": 5, "28_star_struck": (4, (0, .08, 1, .85)),
 "29_inherent_vice": 5, "29_joaquin": 1, "31_toronto_hall": 2, "32_superbad": 0, "32_my_medicine": 1, "33_melbourne_uni": 1, "33_vic_parliament": 3,
 "34_panama": 4, "34_castroville": 3, "37_insatiable": 0, "37_dirty_thirty": 0, "38_slate": 0, "40_centipede3": 0, "41_piranha": 6,
 "42_soderbergh": 1, "42_gfe": 0, "42_entourage": 1, "42_saints_row": 0, "44_ucla": 1, "46_twitchcon": 0, "46_twitch_logo": 0,
 "49_sheytan": 0, "50_umiami": 3, "50_hurricanes": 7,
}
# none usable (-> kinetic text / name label only): 10_lights_camera, 11_sogno_uno, 12_novel, 15_ballad, 18_mensa (Argentina logo), 22_sinner, 22_will_ferrell,
# 25_60min, 25_courthouse, 26_schwarzenegger (wax figure), 37_family_guy, 40_charlie_sheen, 41_life_on_top, 48_climax (wrong film results)
# --- Pexels video picks (index into px_cands[key]["cands"]); all viewed; no children, no body-focused shots ---
PX = dict(law_library=5, bar_exam=1, courtroom=1, law_grad=3, wine_cellar=2, wine_pour=2, vineyard=3, radio_mic=2, radio_onair=5, library_stacks=4,
          ballot_box=0, piano=4, clinic_lab=3, gallery_wall=3, football_field=3, conference_stage=2, church=4, lecture_hall=3, punk_show=3, trophy=3,
          podcast_studio=7, rally=7, phone_app=7, typing=6, book_pages=3, film_reel=0, vintage_tv=1, city_toronto=2, city_chicago=6, city_miami=0,
          city_la=2, nyc=6, stage_lights=2, camera_crew=2, painting_brush=4, dj_decks=4, gaming=3, jewelry=0, newspaper=3, award_stage=3,
          streaming_setup=6, campus_walk=6, texas_capitol=0, calendar=2, birthday_cake=3)
