"""Per-scene visual plan (R1 narration-first). Each entry: list of (anchor phrase, visual) in spoken order; the slot starts at the anchor
(snapped to the nearest speech pause within 0.25 s) and runs to the next anchor. The NUMBER beat and the ID CARD are added automatically
(number = "Number ..." up to the name; ID card = name up to "Then:"), so lists start at "then".
Visuals:  P:then | P:now | PRIV (S4 card) | O:<obj> | X:<pexels key>[#idx] | C:<youtube id> | T:<kinetic text> | special gfx (LOOP1.., BALLOT, PHONE..)
Overlays: B = NOW badge (text, keyword), CH = THEN fact chips, N = name labels (keyword, name, role), S = source tags (keyword, text), K = on-screen text cards
Narration-only claims never get a badge/chip/stat/proof image (see prompt); they sit on a neutral photo or place B-roll."""
E = {}   # scene -> dict(v=[(anchor, visual)], B=(keyword, text), CH=[(keyword, text)], N=[(kw, name, role)], S=[(kw, text)], K=[(kw, text)])
E[1] = dict(v=[("fifty women", "STAT50"), ("and a lot of second acts", "MONTAGE1"), ("on this list there's a woman who passed", "LOOP1"),
               ("there's a woman who ran for governor", "LOOP2"), ("there's a bollywood star", "STACK"), ("they all started", "MONTAGE2"),
               ("so today we're going through", "MONTAGE3"), ("oldest to youngest", "TIMELINE"), ("when they were born", "X:calendar"),
               ("who they were then", "MONTAGE4"), ("and stay to the end", "LOOP3"), ("i'm amuse", "SENPAI")])
E[2] = dict(v=[("then", "P:then"), ("she walked away in 1986", "C:VX-KarBaQ3Y"), ("now", "P:now"), ("in 2007 the art-book", "O:taschen"),
               ("and in 2019 a biopic", "X:film_reel"), ("she even popped up", "O:soulmen")],
            B=("taschen", "Cult icon · Taschen book"), CH=[("first latina superstar", "First Latina superstar")], N=[("samuel", "Samuel L. Jackson", "co-star, Soul Men")], S=[("taschen", "Taschen")])
E[3] = dict(v=[("then", "P:then"), ("people called her", "C:5ma1tPgNxMw"), ("now", "X:radio_mic"), ("starting in 1994", "O:chicago"),
               ("answering listeners", "X:radio_onair"), ("in 2013 she told", "P:now"), ("an autobiography called", "O:inside_seka")],
            B=("radio", "Radio host · Chicago"), CH=[("platinum princess", "“The Platinum Princess”")])
E[4] = dict(v=[("then", "P:then"), ("now", "P:now"), ("she earned a phd", "T:PhD"), ("she became a performance artist", "C:gLWjedddfDs"),
               ("and in 2017 her work", "O:documenta"), ("in 2025 a documentary", "X:film_reel#1")],
            B=("phd", "PhD"), S=[("documenta", "documenta")])
E[5] = dict(v=[("a trained dancer", "P:then"), ("now", "P:now"), ("and in 1998", "X:clinic_lab"), ("for more than a decade", "P:now")],
            B=("1998", "Founded a clinic · 1998"), CH=[("trained dancer", "Trained dancer & actress")], calm=True)
E[6] = dict(v=[("then", "P:then"), ("known for actually", "C:i56AcS28Vi4"), ("now hollywood noticed", "P:now"), ("she played a small role", "O:boogie_nights"),
               ("and a nurse in his next film", "O:magnolia"), ("behind the camera", "X:camera_crew")],
            B=("magnolia", "Boogie Nights · Magnolia"), N=[("paul", "Paul Thomas Anderson", "director")], S=[("magnolia", "IMDb")])
E[7] = dict(v=[("then", "P:then"), ("with over a thousand credits", "X:film_reel#2"), ("now nina actually", "X:clinic_lab#5"),
               ("today she's best known", "P:now"), ("she co-wrote", "X:book_pages"), ("she's spoken at universities", "X:lecture_hall")],
            B=("educator", "Sex educator · author"), CH=[("debuted in 1984", "Debut: 1984")])
E[8] = dict(v=[("then", "P:then"), ("in 1986 she walked away", "X:vintage_tv"), ("now it worked", "C:Nu-6dyjvNiY"), ("she appeared in young guns", "O:young_guns2"),
               ("then became a favorite", "O:rob_zombie"), ("with roles in the devil's", "O:devils_rejects"), ("and 31", "O:31"), ("she was still acting", "P:now")],
            B=("rejects", "Rob Zombie films"), N=[("emilio", "Emilio Estevez", "Young Guns II"), ("rob", "Rob Zombie", "director")], S=[("young", "IMDb")])
E[9] = dict(v=[("then", "P:then"), ("who started in 1983", "X:vintage_tv#2"), ("now this one", "P:now"), ("amber is a licensed", "X:city_la"),
               ("she hosts her own podcast", "X:podcast_studio"), ("she's had guest roles", "O:kominsky"), ("and she's been sober", "C:hucLM3CG6bE"),
               ("she now works", "P:now")],
            B=("kominsky", "The Kominsky Method"), S=[("kominsky", "Netflix")])
E[10] = dict(v=[("then", "P:then"), ("she stepped away in 1997", "X:vintage_tv#3"), ("now she became a radio voice", "C:QTOfHlVLkE0"),
                ("from 2005 she hosted", "X:radio_onair#2"), ("and later moved to siriusxm", "O:siriusxm"), ("she also wrote", "P:now")],
             B=("siriusxm", "SiriusXM radio host"))
E[11] = dict(v=[("then", "P:then"), ("a trained ballerina", "X:stage_lights"), ("now she's a winemaker", "P:now"), ("in 2005 she launched", "X:vineyard"),
                ("called sogno uno", "X:wine_pour"), ("and it got serious reviews", "C:9YfubdHYYkE")],
             B=("winemaker", "Winemaker · Sogno Uno"), CH=[("trained ballerina", "Trained ballerina")])
E[12] = dict(v=[("then", "P:then"), ("from 1988 to 1999", "C:IWo9CXbPDZ4"), ("now she's an artist", "P:now"), ("in 2005 she released", "O:double_h"),
                ("she's a painter", "X:painting_brush"), ("who opened her own gallery", "X:gallery_wall"), ("and in 2007 she published", "X:book_pages#2")],
             B=("painter", "Rapper · painter · novelist"), CH=[("one of the first black women", "1988–1999")])
E[13] = dict(v=[("then", "P:then"), ("as part of a dancing duo", "X:stage_lights#3"), ("now she's one of the few", "P:now"),
                ("more than thirty years in", "C:h9euqA24z5E"), ("and an acting award", "X:city_la#3")],
             B=("thirty", "30+ years in"))
E[14] = dict(v=[("then", "P:then"), ("she's the woman in the nurse outfit", "O:enema"), ("and she appeared in their music video", "P:then"),
                ("she also had a role", "O:private_parts"), ("now", "PRIV")],
             B=("spotlight", "Living privately"), N=[("howard", "Howard Stern", "Private Parts (1997)")], S=[("enema", "Blink-182, 1999")])
E[15] = dict(v=[("then", "P:then"), ("she was so famous", "T:“The Ballad of Chasey Lain”|Bloodhound Gang · 1999"), ("now", "PRIV")],
             B=("private", "Living privately"))
E[16] = dict(v=[("then", "P:then"), ("and it made her", "X:newspaper"), ("now she's a sports personality", "C:j8k3sScz1-0"), ("she retired in 2014", "P:now"),
                ("and became known for fantasy football", "O:siriusxm_fantasy"), ("she's hosted several shows", "X:football_field"),
                ("voiced a character", "X:gaming"), ("and appeared in the showtime", "P:now")],
             B=("fantasy", "SiriusXM fantasy host"))
E[17] = dict(v=[("then", "P:then"), ("and built her own media company", "X:camera_crew#1"), ("now she's become", "P:now"), ("she writes opinion pieces", "X:typing"),
                ("and in 2021", "X:conference_stage#1"), ("made national headlines", "O:tpusa")],
             B=("political", "Political voice"))
E[18] = dict(v=[("then", "P:then"), ("behind the scenes", "X:piano"), ("now remember the woman", "LOOP1"), ("asia went back to school", "X:law_library"),
                ("including a law degree", "O:st_marys"), ("and in april 2026", "PASSED"), ("@INS:silent Asia cards", "ASIA")],
             B=("passed", "Passed the Texas bar"), CH=[("pianist", "Classically trained pianist"), ("mensa", "Mensa member")])
E[19] = dict(v=[("then", "P:then"), ("she built her own company", "X:camera_crew#6"), ("and her 2004 memoir", "X:book_pages#5"), ("now she officially retired", "P:now"),
                ("she's written a novel", "C:6PylP3k0zeA"), ("and in 2025 she said", "X:church")],
             B=("novel", "Bestselling author"))
E[20] = dict(v=[("then", "P:then"), ("now she's one of the best-known", "P:now"), ("she created her own educational", "X:camera_crew#5"),
                ("she's given talks", "X:lecture_hall#2"), ("and in 2012", "P:now")],
             B=("educators", "Sex educator"))
E[21] = dict(v=[("then", "P:then"), ("before all that", "O:brno"), ("now", "PRIV"), ("in 2012 she was inducted", "C:Ja1uXmx2Zxw")],
             B=("business", "Living privately"), CH=[("studied management", "Studied management")])
E[22] = dict(v=[("then", "P:then"), ("and also a businesswoman", "C:oJ30jlh9MoE"), ("now she stopped filming", "X:typing#2"),
                ("wrote a memoir", "T:Sinner Takes All|her memoir"), ("and had a cameo in blades", "O:blades")],
             B=("glory", "Memoir · Blades of Glory"), N=[("will", "Will Ferrell", "Blades of Glory (2007)")])
E[23] = dict(v=[("then", "P:then"), ("now she stepped away", "P:now"), ("she appeared in james gunn's", "O:james_gunn"), ("opposite nathan fillion", "O:nathan_fillion"),
                ("years before gunn made", "C:F98PrfeNPjA"), ("she was also married", "O:john5")],
             B=("series", "James Gunn web series (2008)"), N=[("james", "James Gunn", "director"), ("nathan", "Nathan Fillion", "actor"), ("john", "John 5", "guitarist")])
E[24] = dict(v=[("then", "P:then"), ("she got her own action figure", "T:Her own action figure|2002"), ("now she's been in and out", "X:award_stage"),
                ("she's in two industry", "P:now")],
             B=("fame", "Two Halls of Fame"))
E[25] = dict(v=[("then", "P:then"), ("she even had a small role", "X:film_reel#3"), ("now she might be", "P:now"), ("in 2018 she went public", "C:b1pjA7lW7Hk"),
                ("in 2024 she testified", "X:courtroom#3"), ("she's since appeared", "P:now"), ("and released a documentary", "O:stormy_doc")],
             B=("documentary", "Documentary · Stormy"), K=[("alleged", "Alleged encounter · Trump has always denied it"), ("convicted", "Convicted May 2024 · appeal pending")],
             S=[("2018", "CBS 60 Minutes"), ("testified", "AP")], calm=True)
E[26] = dict(v=[("then", "P:then"), ("now here's the woman", "LOOP2"), ("in the 2003 california", "X:ballot_box"), ("mary was on the ballot", "BALLOT"),
                ("she retired in 2008", "C:9j7jaGjdrbE"), ("after appearing on vh1's", "O:celeb_rehab"), ("and she's worked in radio", "P:now")],
             B=("tenth", "10th of 135 · Governor race"), N=[("arnold", "Arnold Schwarzenegger", "won the 2003 recall")], S=[("ballot", "California Secretary of State")])
E[27] = dict(v=[("then", "P:then"), ("in 2002 while still in college", "O:rutgers"), ("punk-rock themed", "X:punk_show"), ("it made her one of the first", "C:nzAOmGe1S00"),
                ("now more than twenty", "P:now"), ("she's written a sex-advice", "X:typing#3"), ("had cameos", "P:now")],
             B=("runs", "Still runs her company"))
E[28] = dict(v=[("then", "P:then"), ("born karenjit", "P:then"), ("now she pulled off", "C:cU08bnCNAEA"), ("in 2011 she joined", "O:bigg_boss"),
                ("and a year later", "P:now"), ("she hosts the tv show", "O:splitsvilla"), ("runs a cosmetics brand", "O:star_struck"), ("and is a mom of three", "P:now")],
             B=("bollywood", "Bollywood star"), CH=[("karenjit", "Born Karenjit Kaur Vohra")], S=[("pulled", "BBC News")])
E[29] = dict(v=[("then", "P:then"), ("now she quit performing", "P:now"), ("she made her non-adult", "O:ladies_house"), ("and that same year", "O:inherent_vice"),
                ("paul thomas anderson's inherent vice", "C:wZfs22E7JmI"), ("with joaquin phoenix", "O:joaquin")],
             B=("vice", "Inherent Vice · 2014"), N=[("joaquin", "Joaquin Phoenix", "Inherent Vice")])
E[30] = dict(v=[("then", "P:then"), ("now she became a journalist", "P:now"), ("she's written about the industry", "X:typing#4"), ("often about performers'", "X:newspaper#6")],
             B=("beast", "Journalist · The Daily Beast"), S=[("beast", "The Daily Beast")])
E[31] = dict(v=[("then", "P:then"), ("now in 2014", "O:toronto_hall"), ("her application was rejected", "X:city_toronto"), ("she's also had a cameo", "P:now")],
             B=("toronto", "Ran for Toronto mayor"))
E[32] = dict(v=[("then", "P:then"), ("she also had a cameo", "O:superbad"), ("now she retired in 2012", "C:gpFIOVHLEW8"), ("went back to school", "X:campus_walk"),
                ("she's stayed close to music", "P:now"), ("she's appeared in music videos", "O:my_medicine")],
             B=("psychology", "Studied psychology"))
E[33] = dict(v=[("then", "P:then"), ("now she's still working", "P:now"), ("she earned a degree", "O:melbourne_uni"), ("@INS:silent parliament card", "VICPARL")],
             B=("melbourne", "University of Melbourne · 2010"), S=[("melbourne", "University of Melbourne")])
E[34] = dict(v=[("then", "P:then"), ("now she moved behind the camera", "X:camera_crew#3"), ("hosted her own podcast", "X:podcast_studio#3"), ("and was inducted", "P:now")])
E[35] = dict(v=[("then", "T:Top contract star|mid-2000s"), ("now", "PRIV")], B=("private", "Living privately"))
E[36] = dict(v=[("then", "P:then"), ("who also had small roles", "X:film_reel#4"), ("now she's one of the most", "X:camera_crew#4"), ("named director", "P:now"),
                ("she runs her own company", "X:conference_stage")],
             B=("decorated", "Director"))
E[37] = dict(v=[("then", "P:then"), ("now she became the industry's voice", "X:conference_stage#3"), ("she served as president", "X:rally"), ("hosted a sex-education", "P:now")],
             B=("advocacy", "Performers' advocate"))
E[38] = dict(v=[("then", "P:then"), ("now she's a writer", "P:now"), ("she published two memoirs", "O:insatiable"), ("and dirty thirty", "O:dirty_thirty"),
                ("she co-created", "X:podcast_studio#2"), ("and appeared as herself", "C:B9l96IvaQ8U")],
             B=("memoirs", "Author · two memoirs"))
E[39] = dict(v=[("then", "P:then"), ("now she's a respected writer", "P:now"), ("since 2019", "O:slate"), ("she published", "P:then")],
             B=("slate's", "Slate columnist"), S=[("slate's", "Slate")])
E[40] = dict(v=[("then", "P:then"), ("and in 2011 she became", "X:newspaper#1"), ("now she retired", "P:now"), ("she's had roles in horror", "O:centipede3"), ("and works as an actress", "P:now")],
             B=("centipede", "The Human Centipede 3"), N=[("charlie", "Charlie Sheen", "actor")])
E[41] = dict(v=[("a star from 2008", "P:then"), ("now she's best known", "O:piranha"), ("and she had a tv series", "P:now"),
                ("she has said", "X:city_la#4"), ("and in 2025", "P:now")],
             B=("piranha", "Piranha 3D"))
E[42] = dict(v=[("then", "P:then"), ("in 2009 oscar-winning", "O:soderbergh"), ("cast her as the lead", "C:bruDG_bRW1w"), ("a year later", "O:entourage"),
                ("now she retired", "P:now"), ("she wrote a trilogy", "X:book_pages#4"), ("she's a dj", "X:dj_decks"), ("she voiced a character", "O:saints_row"),
                ("and today she's a twitch", "C:8g7TQd-IHlk")],
             B=("twitch", "Twitch streamer · novelist"), N=[("steven", "Steven Soderbergh", "director")], S=[("girlfriend", "IMDb")])
E[43] = dict(v=[("then", "P:then"), ("one of the most awarded", "X:trophy"), ("now", "PRIV")], B=("now", "Living privately"))
E[44] = dict(v=[("then", "P:then"), ("while she was a student", "X:campus_walk#2"), ("now she graduated", "O:ucla"), ("launched her own company", "P:now"),
                ("she's been a public campaigner", "X:rally#5")],
             B=("ucla", "UCLA graduate · campaigner"))
E[45] = dict(v=[("then", "P:then"), ("now", "P:now"), ("she studied art", "X:painting_brush#2")])
E[46] = dict(v=[("then", "P:then"), ("now she's a tech founder", "P:now"), ("in 2023 she launched", "PHONE"), ("she's married", "P:now")],
             B=("clona", "Tech founder · Clona"))
E[47] = dict(v=[("then", "P:then"), ("now in 2022", "O:twitch_logo"), ("that october", "C:a1nlCAE62ng"), ("she jumped into", "C:FOGu8gwXlic"),
                ("and broke her back", "O:twitchcon"), ("she shared her whole recovery", "P:now")],
             B=("twitch", "Twitch streamer"), S=[("broke", "USA Today")])
E[48] = dict(v=[("then", "P:then"), ("now she switched", "X:streaming_setup"), ("where she streams", "X:gaming#4"), ("and she starred", "P:now")],
             B=("climax", "Climax · 2020"))
E[49] = dict(v=[("then", "P:then"), ("but she became", "X:phone_app#2"), ("now she's become", "C:NS2pJcfPLco"), ("she worked as a paralegal", "P:now"),
                ("then as a sports", "X:football_field#2"), ("and today she's a social", "X:phone_app"), ("she launched her own jewelry", "O:sheytan")],
             B=("jewelry", "Jewelry line · 2023"), S=[("critics", "BBC")], calm=True)
E[50] = dict(v=[("then", "P:then"), ("now she stepped away", "P:now"), ("and since 2024", "O:umiami"), ("her goal", "O:hurricanes")],
             B=("miami", "Student · University of Miami"))
E[51] = dict(v=[("and number fifty", "LOOP3"), ("then", "P:then"), ("but in that short window", "X:phone_app#3"), ("now she's become", "C:HlSSzzaaRVs"),
                ("in 2022 she became a mom", "P:now"), ("and she's been very open", "X:podcast_studio#4")],
             B=("podcaster", "Influencer · podcaster"), calm=True)
E[52] = dict(v=[("so that's fifty women", "RANGE"), ("a law student", "GRID"), ("some of them are still", "GRID50"), ("which second act", "COMMENT"), ("i'm amuse", "SENPAI_END")])
# era re-hooks (on-screen only, in the breath) and retention hooks (absolute seconds)
REHOOK = {10: "Next era: the bar exam.", 25: "This era: the governor run.", 38: "End of this era: the youngest on the list."}
HOOKS = [(30, "One of them passed the bar exam."), (76, "Wait till you see who ran for governor."), (120, "The bar exam story is in era two."),
         (360, "The youngest is still coming up."), (720, "Still to come: the youngest on the list."), (1080, "The youngest one is almost here.")]
# animated subtitles: key phrases only (exact spoken words)
SUBS = [(18, "she passed the texas bar exam"), (16, "fantasy football"), (1, "only thirty years old"), (51, "she regrets that part of her life")]
