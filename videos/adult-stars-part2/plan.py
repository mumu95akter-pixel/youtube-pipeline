"""Per-scene visual plan (B1 narration-first, literal first). E[scene] = list of (anchor phrase, visual) in spoken order.
A slot starts at its anchor (snapped into the speech pause just before it) and runs to the next anchor.
Added automatically by build.py: ERA card (scenes 02/12/26/41, on "Era ..."), NUMBER beat ("Number ..." -> name),
BIRTH CARD (name -> next sentence, min 3 s), NOW badge (first Now/Today/These days/Her second act line).
Visuals:  P:then | P:now | O:<obj> (public/images/as2/obj_<scene>_<obj>.jpg) | W:<clip window> | X:<pexels key> | T:<text card>
          PRIV ("NOW: living privately", 2 s) | special gfx: MAP, STAT50, SENPAI, HEAD:<key>, COUNTER, GRID100, AWARD, ENDSCREEN
S6: lines the user kept that were marked CUT IF UNVERIFIED get neutral visuals only (no Olympics/King Kong/Cannes/Still Fabulous/
Love Bomb/cheerleader imagery). S5: no actresses playing real people (Diva Futura trailer frames of "Ilona"/"Eva" are not used)."""
E = {}
E["01"] = [("a former member of the italian parliament", "W:s01_parliament87"), ("just announced she wants to be mayor", "X:rome_campidoglio"),
           ("a doctor who ran for president", "X:white_house"), ("a woman whose face went on taiwan's", "X:taipei_mrt"),
           ("and a woman who paid to launch", "W:s48_hp_dance_pastel"), ("they all started in the same industry", "X:film_projector"),
           ("most of them left it", "X:exit_door"), ("and what they did next", "X:new_chapter"), ("part one was mostly american", "MAP"),
           ("fifty more women", "STAT50"), ("the mayor of rome story", "X:rome_street"), ("the presidential run", "X:calligraphy_brush"),
           ("and the k-pop story", "X:concert_lights"), ("i'm amuse", "SENPAI")]
E["02"] = [("she was thirty-seven", "P:then"), ("that was the", "X:cinema_marquee"), ("she retired in", "X:film_reel"),
           ("today hers is", "W:s02_spelvin_interview"), ("she learned desktop publishing", "X:newspaper_press"),
           ("along the way", "W:s02_police_title"), ("and police academy three", "W:s02_police_cadets"), ("and in two thousand eight", "O:memoir")]
E["03"] = [("early on she moved to italy", "X:vintage_radio"), ("and became the most famous", "P:then"),
           ("these days she wants back", "O:election"), ("in nineteen eighty-seven", "W:s03_tribuna87"), ("she served until", "X:montecitorio#1"),
           ("she married the artist", "T:1991|Married the artist Jeff Koons"), ("and on november twenty-sixth", "HEAD:foglio"),
           ("and announced she wants to be mayor", "X:rome_campidoglio#1"), ("she wouldn't say", "X:rome_forum"),
           ("but she did say", "P:now")]
E["04"] = [("in her first act", "P:then"), ("she was the boss", "O:portrait80s"), ("with her husband", "X:film_camera_vintage"),
           ("in nineteen eighty-nine", "T:1989|Music video for the punk band Die Ärzte"), ("now that company", "X:empty_office"),
           ("she left the business", "X:quiet_street")]
E["05"] = [("she was one of the most elegant", "P:then"), ("she had a cameo", "W:s05_ten_title"), ("with dudley moore", "W:s05_ten_moore"),
           ("and when brian de palma", "W:s05_bodydouble_title"), ("the part went to", "W:s05_bodydouble_wasson"),
           ("her second act", "PRIV"), ("she stepped away", "X:quiet_lake")]
E["06"] = [("she was the most famous french", "P:then"), ("and later a role in henry", "W:s06_henryjune_title"), ("with uma thurman", "W:s06_henryjune_uma"),
           ("today she's a voice", "P:now"), ("from two thousand one", "W:s06_lahaie_mic"), ("and she's written several books", "O:salon"),
           ("and at the london olympics", "W:s06_lahaie_mic_close")]
E["07"] = [("she was one of the top stars", "P:then"), ("and before any of that", "X:film_set_lights"), ("these days she's back", "PRIV"),
           ("for years she worked", "X:makeup_brushes"), ("and these days she lives", "X:makeup_chair")]
E["08"] = [("she was one of the biggest names", "P:then"), ("and open about her native american", "X:dreamcatcher"),
           ("she retired in", "X:sunset_road"), ("now she's a musician", "P:now"), ("she released an album", "O:musicvideo"),
           ("and wrote an autobiography", "W:s08_hyapatia_now")]
E["09"] = [("she started in the mainstream", "P:then"), ("played jade", "W:s09_mwc_shoestore"), ("and had parts in predator", "W:s09_predator2_title"),
           ("that same year", "X:hospital_corridor"), ("in nineteen ninety-one", "X:closed_door"), ("today she's in the industry's", "PRIV"),
           ("and she has stayed", "X:quiet_beach")]
E["10"] = [("she was the late bloomer", "P:then"), ("before the industry", "X:calculator_ledger"), ("and ran a home-building", "X:house_framing"),
           ("she didn't start until", "T:2003|Started at 37"), ("today she runs things", "P:now"), ("she built her own online", "X:laptop_business")]
E["11"] = [("she was the biggest italian", "P:then"), ("she stopped performing", "X:rome_vespa"), ("these days she's an italian tv", "P:now"),
           ("she acted in asia argento's", "T:2000|Scarlet Diva, directed by Asia Argento"), ("joined the reality show", "W:s11_fattoria_house"),
           ("hosted music tv", "W:s11_selen_interview"), ("and became a familiar guest", "X:tv_studio")]
E["12"] = [("she was the dutch star", "P:then"), ("and even got her own tv series", "T:1992|Her own TV series on M6"),
           ("now she's an environmental activist", "X:forest_canopy"), ("she left that same year", "X:french_countryside"),
           ("and becoming a mother", "X:protest_placards"), ("she campaigned against bullfighting", "T:Campaigned against bullfighting"),
           ("and she even ran for office", "X:ballot_box")]
E["13"] = [("in the nineties", "X:prague_old_town"), ("these days she writes crime novels", "P:then"), ("about a retired star", "X:typewriter_crime"),
           ("she's been on the german version", "P:now"), ("and in two thousand four", "X:european_parliament"),
           ("she got less than one percent", "T:2004|Less than 1% of the vote")]
E["14"] = [("she started in nineteen ninety-four", "P:then"), ("and here's the twist", "X:spray_paint"), ("in twenty eleven", "X:la_street_art"),
           ("it was her", "P:now"), ("with her husband", "X:la_murals")]
E["15"] = [("she was one of the most talked-about", "P:then"), ("then she climbed into", "W:s15_ecw_entrance"), ("from nineteen ninety-nine", "X:wrestling_ring"),
           ("today she's a heavy metal", "P:now"), ("and in twenty ten", "W:s15_jasmin_podcast")]
E["16"] = [("she was germany's biggest", "P:then"), ("her second act", "X:tv_studio#1"), ("she quit in two thousand", "W:s16_schaffrath_lowerthird"),
           ("and moved into german tv", "W:s16_schaffrath_drama_still"), ("in twenty seventeen", "P:now")]
E["17"] = [("she was a top star", "W:s17_hgg_title"), ("with a small role in spike", "W:s17_hgg_spikelee"), ("in nineteen ninety-eight", "W:s17_hgg_denzel"), ("that same year", "X:office_boxes"),
           ("it grew fast", "T:Grew fast, then went bankrupt"), ("today she's in three", "PRIV")]
E["18"] = [("she was one of the first", "P:then"), ("with a role in the nineteen ninety-eight", "O:vbt"), ("diaz and christian slater", "W:s18_vbt_diaz"),
           ("these days she lives privately", "PRIV")]
E["19"] = [("early on from nineteen ninety-three", "P:then"), ("working with the same agency", "W:s19_divafutura_title"), ("she left in two thousand one", "X:italian_piazza"),
           ("now italy knows her", "P:now"), ("she's been a regular commentator", "W:s19_henger_fattivostri"), ("and a talent show judge", "P:now"),
           ("and in twenty twenty-four", "T:2024|Portrayed in the film Diva Futura")]
E["20"] = [("in her first act", "P:then"), ("she starred in the mainstream film", "W:s20_rai_title"), ("her second act", "O:rai"),
           ("media executive", "P:now"), ("after her husband died", "X:newsroom")]
E["21"] = [("at the start", "P:then"), ("and it turned into", "X:laptop_ad"), ("today she's a woman of faith", "P:now"),
           ("in two thousand six", "W:s21_moran_church_name"), ("she's worked for a nonprofit", "W:s21_moran_church_talk"), ("and in twenty thirteen", "X:church_interior")]
E["22"] = [("back then she started", "P:then"), ("then in two thousand came", "T:2000|A court pulled the film from cinemas"),
           ("these days she's one of", "W:s22_anderson_close"), ("in two thousand one", "W:s22_anderson_book_hard"), ("in two thousand six came", "W:s22_anderson_laugh"),
           ("and the woman who directed", "X:directors_chair")]
E["23"] = [("in the mid-nineties", "P:then"), ("then she moved to the other side", "X:film_camera_vintage#1"), ("she co-wrote and co-directed", "W:s23_coralie_despentes"),
           ("now she's a novelist", "P:now"), ("with books published", "O:voiehumide")]
E["24"] = [("she was a star of the early", "P:then"), ("her second act", "X:union_meeting"), ("since twenty eighteen", "W:s24_evans_cnn_solo"),
           ("she's also a gamer", "X:gaming_setup"), ("with a guest spot", "P:now")]
E["25"] = [("today she's a working actress", "W:s25_blanco_buenafuente"), ("the cult netflix comedy", "W:s25_paquita_title"),
           ("and the lockdown comedy", "W:s25_paquita_neon")]
E["26"] = [("and it starts with", "X:white_house#1"), ("at the start before", "P:then"), ("not a medical doctor", "X:physical_therapy"),
           ("in twenty eleven at thirty-two", "X:california_highway"), ("and here's the run", "X:campaign_rally"), ("with the rapper coolio", "T:2017|Running mate: the rapper Coolio"),
           ("coolio later left", "T:About 17 months in, the campaign ended"), ("these days she's still working", "P:now"), ("and in twenty twenty-three", "T:2023|Featured in Netflix's documentary Money Shot")]
E["27"] = [("now she's a cosplay", "P:then"), ("she debuted at san diego", "X:comic_con"),
           ("she's even published", "P:now")]
E["28"] = [("from two thousand one", "P:then"), ("then she retired", "X:martial_arts"), ("in twenty seventeen it paid off", "W:s28_jailbreak_title"),
           ("she played the villain", "W:s28_jailbreak_fight"), ("doing her own fight", "W:s28_jailbreak_gang"), ("in twenty eighteen", "O:memoir"),
           ("today she works as", "W:s28_tran_close")]
E["29"] = [("these days she works", "W:s29_wild_interview"), ("she played a nurse", "W:s29_joban_logo"), ("and acted in several", "P:now")]
E["30"] = [("in her first act", "P:then"), ("then put her in front", "X:tv_studio#2"), ("then hollywood called", "W:s30_zm_banks_bar"),
           ("with seth rogen", "W:s30_zm_rogen_banks"), ("and from twenty eleven", "W:s30_morgan_radio"), ("today she's back", "P:now")]
E["31"] = [("she started at nineteen", "P:then"), ("today she's one of france's", "W:s31_ovidie_realisatrice"),
           ("her films have aired", "W:s31_pornocracy_filmby"), ("an investigation into", "W:s31_pornocracy_office")]
E["32"] = [("back then she made", "P:then"), ("then spent seven years", "X:tv_studio#3"), ("these days she's a pop singer", "W:s32_clara_studio"),
           ("she released three albums", "P:now"), ("finished sixth", "W:s32_dals_clara"), ("launched her own cabaret", "X:paris_theatre")]
E["33"] = [("she was an award-winning", "P:then"), ("now she's a painter", "X:painting_easel"), ("she walked away", "W:s33_ketcham_drdrew"),
           ("under her real name", "W:s33_ketcham_author"), ("i am jennie", "O:memoir"), ("and went back to college", "P:now")]
E["34"] = [("she may have the most surprising", "P:then"), ("a junior olympics swimmer", "X:swimming_pool"), ("a classically trained oboe", "X:oboe"),
           ("and a san jose state", "X:graduation_caps"), ("then she became one of the most awarded", "T:Early 2010s|One of the most awarded performers & directors"), ("she's been out of the spotlight", "PRIV")]
E["35"] = [("she was the biggest brazilian", "X:sao_paulo"), ("then she went horror", "W:s35_zombeach_beach"), ("from twenty ten", "T:From 2010|Brazilian horror & genre films"), ("with titles like", "W:s35_zombeach_title"),
           ("in twenty eighteen", "X:empty_cinema"), ("today she lives privately", "PRIV")]
E["36"] = [("and here's the calligraphy", "X:calligraphy_brush#1"), ("at the start she debuted", "P:then"), ("then something nobody", "X:shanghai_night"),
           ("in twenty ten she joined", "COUNTER"), ("in twenty thirteen eight chinese", "X:calligraphy_brush#2"), ("reportedly sold at auction", "X:auction_gavel"),
           ("chinese calligraphy purists", "X:calligraphy_paper"), ("her fans didn't care", "P:now"), ("today she's retired", "X:tokyo_street")]
E["37"] = [("she was a japanese-canadian", "P:then"), ("she quit around", "X:manila_skyline"), ("these days she's in mainstream", "P:now"),
           ("in twenty twenty-four she acted", "W:s37_pulangaraw_title"), ("a big-budget filipino", "W:s37_pulangaraw_ozawa"), ("she also runs businesses", "O:pulangaraw")]
E["38"] = [("now she's in music", "P:then"), ("she became a dj", "O:dj1"), ("and in twenty fourteen", "W:s38_lupe_dropthebeat")]
E["39"] = [("from two thousand nine", "P:then"), ("now she sings", "P:now"), ("in twenty twenty-four she became", "W:s39_calamatix_stage"),
           ("which put out its first", "W:s39_calamatix_sing")]
E["40"] = [("in her first act", "X:san_diego"), ("her second act", "W:s40_brittni_fox_solo"), ("after leaving she became", "P:now"),
           ("in twenty sixteen she married", "W:s40_brittni_testimony")]
E["41"] = [("and somewhere in this last", "X:taipei_mrt#1"), ("she started in twenty eleven", "P:then"), ("during that break", "W:s41_dahl_deadlift"),
           ("she came back in twenty nineteen", "X:microphone_stage"), ("today she campaigns", "P:now")]
E["42"] = [("back then she had", "P:then"), ("today she's kept", "X:hiroshima"), ("after leaving she wrote", "W:s42_garo_title"),
           ("and played a recurring villain", "W:s42_garo_goldstorm"), ("she also starred in", "P:now")]
E["43"] = [("her face went on taiwan's", "X:taipei_mrt#2"), ("she started in two thousand eight", "P:then"), ("but in taiwan", "X:taipei_101"),
           ("in twenty fifteen she had", "T:2015|Lead role in the Taiwanese film Sashimi"), ("and that same year her face", "X:easycard_gate"),
           ("politicians objected", "W:s43_presser_official"), ("there were calls", "W:s43_presser_room"), ("and the cards sold out", "W:s43_presser_bow"),
           ("she's also been in an idol group", "P:now")]
E["44"] = [("she was a fine arts", "P:then"), ("now she's a writer", "W:s44_miller_titlewall"), ("she quit in twenty seventeen", "W:s44_miller_lowerthird"),
           ("and now makes youtube videos", "P:now")]
E["45"] = [("she studied design", "P:then"), ("since twenty sixteen", "T:Since 2016|Columnist for MicroMega magazine"), ("she gave a tedx", "W:s45_nappi_tedxbari"),
           ("and in twenty twenty-four", "P:now")]
E["46"] = [("she was studying psychology", "P:then"), ("in twenty fifteen she won", "T:2015|Best New Starlet and Best Actress"), ("her second act", "W:s46_cruise_booth"),
           ("dj and producer", "P:now"), ("she left in twenty eighteen", "W:s46_cruise_decks")]
E["47"] = [("she was an award-winning actress", "P:then"), ("today she's a designer", "P:now"), ("in twenty twelve she launched", "O:jewelry"),
           ("then a swimwear brand", "X:beach_fabric"), ("she appeared in hbo's", "T:2022|Appeared in HBO's Euphoria"), ("and in twenty twenty-five", "X:city_night")]
E["48"] = [("and here she is", "P:now"), ("her first career", "P:then"), ("from two thousand nine", "X:idol_stage"),
           ("a year after leaving", "X:tokyo_street#1"), ("then in twenty eighteen", "O:kpop2018"), ("she funded her own", "W:s48_hp_dance_pastel"),
           ("and debuted with it", "W:s48_hp_dance_galaxy"), ("she retired on her thirtieth", "T:August 2023|Retired on her 30th birthday"),
           ("today she runs her own", "X:fashion_studio"), ("and in twenty twenty-six", "P:now")]
E["49"] = [("these days she's still working", "P:then"), ("in twenty twenty-three she became", "T:2023|First Black woman to win Female Performer of the Year"), ("and in twenty twenty-five", "P:now")]
E["50"] = [("early on in twenty fifteen", "P:then"), ("she'd already left", "T:2015|Oregon State University"), ("she pleaded guilty", "W:s50_kendra_court"),
           ("now she works for herself", "P:now"), ("instead of disappearing", "X:la_skyline")]
E["51"] = [("in her first act", "P:then"), ("when a classmate", "T:2014|A freshman at Duke University"), ("she went on national tv", "W:s51_knox_cnn_wide"),
           ("and lifetime later", "T:A TV movie inspired by her story"), ("today she's moved on", "PRIV"), ("she graduated from duke", "X:graduation_caps#1"),
           ("she has said she no longer", "X:quiet_lake#1")]
E["52"] = [("so that's fifty more women", "GRID100"), ("a former member of parliament", "P@03:now"), ("a doctor who ran", "P@26:now"), ("a crime novelist", "P@13:now"),
           ("a preacher", "P@40:now"), ("a union president", "P@24:now"), ("an action-movie villain", "P@28:now"), ("a face on a country's", "P@43:then"),
           ("and a k-pop founder", "P@48:now"), ("put part one and part two", "GRID100"), ("the industry lasted", "X:sunset_road#1"),
           ("which second act surprised", "X:comments_phone"), ("and if you missed part one", "ENDSCREEN")]

# Pexels picks per key, in order of use: X:key -> PX[key][0], X:key#n -> PX[key][n] (reviewed on the candidate sheets; no children, no logos)
PX = {"auction_gavel": [1], "ballot_box": [6], "basketball_court": [1], "beach_fabric": [1], "calculator_ledger": [5], "california_highway": [3],
      "calligraphy_brush": [3, 0, 1], "calligraphy_paper": [1], "campaign_rally": [3], "church_interior": [4], "cinema_marquee": [0], "city_night": [3],
      "closed_door": [0], "comic_con": [5], "comments_phone": [4], "concert_lights": [6], "courthouse": [0], "directors_chair": [3], "dreamcatcher": [5],
      "duke_chapel": [3], "easycard_gate": [1], "empty_cinema": [6], "empty_office": [2], "european_parliament": [4], "exit_door": [2],
      "fashion_studio": [6], "film_camera_vintage": [0, 4], "film_projector": [0], "film_reel": [1], "film_set_lights": [0], "forest_canopy": [0],
      "french_countryside": [1], "gaming_setup": [0], "graduation_caps": [1, 5], "hiroshima": [6], "hospital_corridor": [2], "house_framing": [7],
      "idol_stage": [6], "italian_piazza": [6], "la_murals": [1], "la_skyline": [4], "la_street_art": [3], "laptop_ad": [1], "laptop_business": [4],
      "magazine_pages": [4], "makeup_brushes": [5], "makeup_chair": [7], "manila_skyline": [6], "martial_arts": [1], "microphone_stage": [0],
      "montecitorio": [1, 7], "new_chapter": [5], "newspaper_press": [6], "newsroom": [6], "oboe": [5], "office_boxes": [6], "oregon_state": [0],
      "painting_easel": [2], "paris_theatre": [4], "physical_therapy": [3], "prague_old_town": [0], "protest_placards": [2], "quiet_beach": [0],
      "quiet_lake": [4, 2], "quiet_street": [3], "rome_campidoglio": [1, 7], "rome_forum": [2], "rome_street": [1], "rome_vespa": [1], "san_diego": [0],
      "sao_paulo": [4], "shanghai_night": [6], "spray_paint": [1], "sunset_road": [1, 3], "superhero_cape": [1], "swimming_pool": [2], "taipei_101": [6],
      "taipei_mrt": [6, 4, 7], "tokyo_street": [0, 2], "tv_studio": [1, 2, 0, 3], "typewriter_crime": [5], "union_meeting": [3], "vintage_radio": [2],
      "white_house": [0, 1], "wrestling_ring": [3]}
# clip windows: usable source range inside the window (s) and crop (x0,y0,x1,y1) baked at cut time (S1 / S2 / S7: chyrons and logos out)
WIN = {"s01_parliament87": dict(rng=(0.0, 7.0)), "s06_lahaie_mic_close": dict(rng=(0.0, 4.0)),
       "s23_coralie_despentes": dict(crop=(0.15, 0.0, 0.95, 0.8)),
       "s15_jasmin_podcast": dict(crop=(0.25, 0.48, 0.75, 1.0)),
       "s24_evans_cnn_solo": dict(crop=(0.16, 0.0, 0.82, 0.66)),
       "s33_ketcham_drdrew": dict(crop=(0.12, 0.0, 0.88, 0.76)), "s33_ketcham_author": dict(crop=(0.12, 0.0, 0.88, 0.76)),
       "s40_brittni_fox_solo": dict(crop=(0.15, 0.0, 0.85, 0.7)),
       "s43_presser_official": dict(crop=(0.12, 0.0, 0.88, 0.76)), "s43_presser_room": dict(crop=(0.12, 0.0, 0.88, 0.76)), "s43_presser_bow": dict(crop=(0.12, 0.0, 0.88, 0.76)),
       "s50_kendra_court": dict(crop=(0.1, 0.0, 0.9, 0.8)),
       "s51_knox_cnn_wide": dict(crop=(0.15, 0.0, 0.85, 0.7)), "s51_knox_cnn_close": dict(crop=(0.15, 0.0, 0.85, 0.7))}
