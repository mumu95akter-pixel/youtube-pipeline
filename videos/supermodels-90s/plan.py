"""Per-scene visual plan (B1 narration-first, literal first). E[scene] = list of (anchor phrase, visual) in spoken order.
A slot starts at its anchor (snapped into the pause just before it) and runs to the next anchor.
Added automatically by build.py: ERA card (02/14/26 on the spoken era line; 41 = text card in the 2.0 s pre-gap, no spoken line),
NUMBER beat ("Number ..." -> name), BIRTH CARD (name sentence, min 3 s, THEN|NOW or the private lock), NOW badge.
Visuals:  P:then | P:now | P@NN:role (another entry's photo) | O:<obj> (public/images/sm90/obj_<scene>_<obj>.jpg) | W:<clip window>
          X:<pexels key>[#n] | T:<top>|<big>[|<small>] text card | PRIV ("NOW: living privately")
          special gfx: BIGSIX (6 greyed names, red line, "NOT THEM"), FACES (12 list faces in colour), SENPAI, GRID50, ENDSCREEN
Safety: S1 no swimwear/lingerie/VS/Playboy/Pirelli/Wonderbra imagery (Pirelli, SI covers, "Hello boys" = neutral text only);
S3 music videos = text cards only; S5 no children; S6 no private-house exteriors; S7 no courtroom/prison/tabloid imagery (the
Kathy Ireland lawsuit and the Sarkozy case are text cards); S8 Ghauri = private card, no recent photo, no family."""
E = {}
E["01"] = [("you know naomi", "BIGSIX"), ("this video isn't about them", "BIGSIX"), ("it's about the other fifty", "FACES"),
           ("the faces on the same covers", "X:magazine_stack"), ("on the same runways", "X:runway_lights"),
           ("one of them built a licensing empire", "X:furniture_showroom"), ("and this year, she sued", "T:2026|$100,000,000 claimed|allegations, not proven"),
           ("one of them became the first lady", "W:s16_first_ladies"), ("one of them disappeared from fashion", "X:magazine_pages"),
           ("came back on the cover of vogue", "T:September 2026|Back on the cover of Vogue"),
           ("one of them is in the biggest movie", "W:s01_doomsday_team"), ("and one of them won one of the toughest", "W:s01_comanche_dock"),
           ("and a few of them starred in music videos", "X:retro_tv"), ("fifty forgotten supermodels of the nineties", "X:runway_lights#1"),
           ("who they were then", "X:camera_flashes"), ("the lawsuit", "T:Number 2|The lawsuit"), ("i'm amuse", "SENPAI")]
E["02"] = [("she's seventy, from manila", "X:manila_skyline"), ("back then, she walked for thierry mugler", "P:then"),
           ("her walk was famous", "X:runway_walk"), ("she retired in nineteen ninety-four", "X:tv_studio"),
           ("and in june twenty twenty-five", "W:s02_bayle_vogue_coat"), ("at sixty-eight", "W:s02_bayle_vogue_gown"),
           ("asked about a comeback", "T:Asked about a comeback|“That is a resounding no!”")]
E["03"] = [("you remember her from the swimsuit covers", "T:Late '80s – early '90s|Swimsuit-issue covers"),
           ("most models from that era", "P:then"), ("she got an empire", "W:s03_ireland_gma_a"),
           ("in nineteen ninety-three, she started a brand", "X:socks"), ("that company, kathy ireland worldwide", "X:furniture_showroom#1"),
           ("flooring, home goods", "X:home_goods"), ("even rv interiors", "X:rv_interior"),
           ("products with her name on them", "T:Kathy Ireland Worldwide|Billions a year in retail sales"),
           ("forbes once put her own fortune", "T:Forbes|~$420,000,000"), ("and then, in march twenty twenty-six", "X:santa_barbara"),
           ("she and her husband sued", "T:Santa Barbara Superior Court · March 2026|Lawsuit vs. her business managers"),
           ("they claim the managers drained", "T:Claimed damages|Up to $100,000,000|allegations, not proven"),
           ("one of the people she sued", "T:A defendant|Has called the claims false"),
           ("it's early in the case", "T:Early in the case|Nothing proven in court"),
           ("a supermodel who out-earned", "W:s03_ireland_gma_b"), ("and now, she's fighting", "P:now")]
E["04"] = [("back then, she was the face", "P:then"), ("in nineteen ninety-four, people magazine", "T:People, 1994|50 Most Beautiful People|first full-figured model"),
           ("in nineteen ninety-eight, she became revlon's", "X:lipstick"), ("these days, she's an activist", "P:now"),
           ("she's had her own clothing lines", "X:clothing_rack"), ("and even a collectible doll", "T:Emme|A collectible doll in her likeness")]
E["05"] = [("in nineteen eighty-nine, time magazine", "T:TIME, 1989|“The Body”"), ("these days, she runs a wellness", "X:green_drink"),
           ("in twenty twenty-four, she revealed", "P:then"), ("she has said she's in remission", "T:2017 diagnosis · revealed 2024|Says she's in remission"),
           ("that choice got a lot of attention", "X:doctor_office"), ("and in april twenty twenty-six", "W:s05_macpherson_closeup"),
           ("she was the first one unmasked", "W:s05_macpherson_unmask")]
E["06"] = [("back then, she was one of the highest-paid", "P:then"), ("and she married a rock star", "T:1985|Married Simon Le Bon of Duran Duran"),
           ("forty-one years later", "T:41 years|Still married"), ("she never really stopped modeling", "P:now"),
           ("and for fun, she once co-drove", "X:vintage_race_car")]
E["07"] = [("in nineteen ninety-two, a makeup artist", "X:makeup_artist"), ("overnight, she became the face of grunge", "P:then"),
           ("she stepped away in nineteen ninety-eight", "X:quiet_home_window"), ("then she came back, with long silver hair", "P:now"),
           ("in twenty twenty-three, she fell", "T:Valentino couture, 2023|Fell, kicked off her heels, finished barefoot")]
E["08"] = [("in nineteen eighty-eight, she signed", "P:then"), ("one of the biggest beauty deals", "T:Estée Lauder, 1988|A reported $6,000,000 contract"),
           ("she married ric ocasek", "X:vinyl_record"), ("since then, she's become a writer", "O:nofilter"), ("she writes and posts", "P:now"),
           ("and in july twenty twenty-six", "X:italian_lake")]
E["09"] = [("in nineteen ninety-two, she made history", "P:then"), ("she was the first black model", "T:Revlon, 1992|First Black model with an exclusive cosmetics contract"),
           ("she was also in spike lee's", "T:1991|Jungle Fever, dir. Spike Lee"), ("now, she's a writer", "X:magazine_pages#1"),
           ("and she still talks", "P:now")]
E["10"] = [("you've seen her even if", "P:then"), ("she's the woman in george michael's", "T:George Michael, “Too Funky”, 1992|The woman in the video"),
           ("for years, she was also known", "X:paris_street"), ("today, she's still modeling in paris", "P:now"),
           ("and she's built a second career", "X:film_set")]
E["11"] = [("back then, she walked for dior", "P:then"), ("then, in nineteen ninety-six", "T:1996|A phone call from Nelson Mandela"),
           ("that call changed her life", "T:2006|Founded her charity, AMOR"), ("and it has opened maternity hospitals", "X:hospital_exterior"),
           ("these days, she lives in monaco", "X:monaco_harbour"), ("where she's also served", "P:now")]
E["12"] = [("in nineteen ninety-three, she became mtv's", "P:then"), ("she was a revlon face", "T:MTV · House of Style · America's Funniest Home Videos|First Latina VJ, 1993"),
           ("now, she's still on tv", "P:now"), ("and she's married to the singer", "T:2015|Married Richard Marx")]
E["13"] = [("she was everywhere in the nineties", "P:then"), ("a six-year beauty contract", "T:Elizabeth Arden|Six-year beauty contract"),
           ("and even batman and robin", "T:Batman & Robin, 1997|Nora Fries, Mr. Freeze's wife"),
           ("since then, she's moved back to sweden", "X:stockholm"), ("and in twenty twenty-two she got married", "P:now"),
           ("in twenty twenty-four, at miami", "X:miami_beach_promenade")]
E["14"] = [("she was working as a car mechanic", "X:car_mechanic"), ("when calvin klein picked her", "P:then"),
           ("she became the first asian model", "T:Prada|First Asian model to walk · first model of color to open a show"),
           ("today, she's married", "P:now"), ("but she's not done", "T:2025|One of the faces of the Pirelli Calendar")]
E["15"] = [("in the nineties, she was one of the best-known", "P:then"), ("and she turned up in films like wild wild west", "O:www"),
           ("then she went into a business", "O:flowers"), ("her brand, frederique's choice", "X:flower_market"), ("she's made tv shows", "P:now"),
           ("and in twenty eleven, marie claire", "T:Marie Claire, 2011|Entrepreneur of the Year")]
E["16"] = [("in the nineties, she was one of the highest-paid", "P:then"), ("in nineteen ninety-seven, she walked away", "X:vinyl_record#1"),
           ("her first album", "T:2002|“Quelqu'un m'a dit”|a huge hit in France"), ("then, in two thousand eight", "W:s16_bruni_podium"),
           ("she was france's first lady", "T:First Lady of France|2008 – 2012"), ("she's still making records", "P:now"),
           ("and she's stood by her husband", "W:s16_sarkozy_podium"), ("on november thirtieth", "T:Paris Court of Appeal · Nov 30, 2026|Conviction upheld (Libya financing case)|He is appealing to the Cour de cassation"),
           ("from the runway, to the elysee palace", "X:paris_elysee")]
E["17"] = [("she was one of the biggest models", "P:then"), ("and the woman in guns n' roses'", "T:Guns N' Roses, “November Rain”, 1992|The bride in the video"),
           ("she married the businessman", "T:1995|Married Peter Brant"), ("she still models now and then", "P:now"),
           ("her family went through", "X:candle_light")]
E["18"] = [("she was one of the best-known black models", "P:then"), ("she also popped up in woody allen's", "T:1998|Celebrity, dir. Woody Allen"),
           ("later, she became a tv judge", "P:now"), ("and she wrote a guide", "T:Her guide for new models|The Complete Idiot's Guide to Being a Model")]
E["19"] = [("back then, she was a calvin klein face", "P:then"), ("and she starred opposite", "T:1990|Wild Orchid"),
           ("they married in nineteen ninety-two", "T:1992|Married Mickey Rourke"), ("since then, she's become an advocate", "X:open_book"),
           ("in her twenty eleven memoir", "T:2011 memoir|Beauty, Disrupted"), ("she now works with the model alliance", "P:now")]
E["20"] = [("in nineteen ninety, she was the woman", "T:Chris Isaak, “Wicked Game”, 1990|The woman on the beach"),
           ("it's still one of the most famous", "P:then"), ("today, she's a photographer", "X:film_camera"), ("with her own exhibitions", "O:exhibit"),
           ("she co-founded nylon", "T:1999|Co-founded Nylon magazine"), ("and she's still modeling", "P:now")]
E["21"] = [("in the early nineties, she was one", "P:then"), ("then, in the early two thousands", "X:empty_runway"),
           ("for more than twenty years", "T:20+ years|Almost nothing"), ("then, in september twenty twenty-six", "P:now"),
           ("it was her first vogue cover", "T:Vogue|Last cover: June 1995 → Next: September 2026"), ("that's the comeback of the year", "X:camera_flashes#1")]
E["22"] = [("you might remember her from the cover", "T:John Mellencamp, 1991|“Whenever We Wanted” album cover"),
           ("she was married to him", "T:1992 – 2011|Married to John Mellencamp"), ("back then, she worked with avedon", "P:then"),
           ("and she walked for versace", "X:runway_walk#1"), ("now, she lives in california", "P:now")]
E["23"] = [("the red hair made her famous", "P:then"), ("then she went to hollywood", "T:1993|Last Action Hero, with Arnold Schwarzenegger"),
           ("in twenty thirteen, she was diagnosed", "T:2013|Thyroid cancer · surgery"), ("she came through it", "P:now"),
           ("she still acts", "X:film_set#1")]
E["24"] = [("she married rod stewart in nineteen ninety", "P:then"), ("they split up", "T:1990 – 1999|Married to Rod Stewart"),
           ("these days, she puts her name behind wildlife", "P:now"), ("and she started her own fund for lowland gorillas", "X:gorilla"),
           ("she also had her own tv series", "T:TV series|Rachel Hunter's Tour of Beauty"),
           ("and in january twenty twenty-six", "X:jungle"), ("she was the first one voted out", "T:I'm a Celebrity… Australia, 2026|First one voted out")]
E["25"] = [("in nineteen ninety-five, she was on the cover", "T:1995|Cover of America's best-known swimsuit issue"), ("she also worked for l'oreal", "P:then"),
           ("back home, she's still the czech republic's", "X:prague"), ("she was the face of the very first issue", "T:April 1994|First issue of Czech Elle"),
           ("and in august twenty twenty-six", "X:jewelry"), ("her partner is a big star there too", "P:now")]
E["26"] = [("she was the face of covergirl", "X:makeup_compact"), ("you know her as anck-su-namun", "P:then"),
           ("since then, she's run a foundation", "P:now"), ("she wrote a memoir", "T:Memoir|Straight Walk"), ("and she's still acting", "X:film_set#2")]
E["27"] = [("she was discovered in a berlin cafe", "X:berlin_cafe"), ("within five years, she was the muse", "P:then"),
           ("and in september nineteen ninety-four", "T:September 1994|Vogue and Harper's Bazaar covers, same month"),
           ("and she's still working", "T:May 2025|German Vogue cover at 54"), ("these days, she lives in germany", "P:now")]
E["28"] = [("in the early nineties, she was the face", "P:then"), ("and one of the first women of south asian descent", "T:Chanel · Versace · Valentino|One of the first South Asian women on a Vogue cover"),
           ("then, in nineteen ninety-seven", "X:empty_runway#1"), ("she married, had two children", "PRIV"), ("no comeback tour", "X:quiet_lake")]
E["29"] = [("she was the model with the shaved head", "P:then"), ("she got the tattoo while modeling in japan", "X:tokyo_street"),
           ("since then, she's become a dj", "P:now"), ("under the name dj evalicious", "X:dj_decks"),
           ("in twenty eleven, she walked for gaultier", "T:2011|Back on the Gaultier runway"), ("and in twenty twenty-four", "T:2024|Big Brother Célébrités (Québec)")]
E["30"] = [("she was a nineties model", "P:then"), ("then she switched to acting", "T:Coyote Ugly (2000) · I, Robot (2004)|From model to actress"),
           ("then she played erin reagan", "P:now"), ("and she's still playing her", "T:2025|Boston Blue")]
E["31"] = [("in nineteen ninety, she arrived in paris", "X:paris_street#1"), ("within two weeks", "P:then"),
           ("now, she lives in the san francisco bay area", "X:san_francisco"), ("she writes about fashion", "P:now"),
           ("one of the most famous private collections", "X:couture_dress")]
E["32"] = [("in nineteen ninety-six, she was on the swimsuit-issue cover", "T:1996|Swimsuit-issue cover · Guess girl"),
           ("in argentina, she's still a superstar", "P:now"), ("she works with charities", "P:then"),
           ("in twenty twenty-three, she got her own documentary", "T:2023|Her own documentary"),
           ("and in twenty twenty-six, her son skied", "T:Argentina · Milano Cortina 2026|Her son skied at the Winter Olympics")]
E["33"] = [("back then, she was sarah o'hare", "P:then"), ("she walked for chanel", "X:runway_walk#2"),
           ("in nineteen ninety-nine, she married", "T:1999|Married Lachlan Murdoch"), ("she hosted australia's next top model", "P:now"),
           ("today she's a philanthropist", "X:research_lab")]
E["34"] = [("in the nineties, she was a model", "P:then"), ("then she became mystique", "T:X-Men, 2000|Mystique"),
           ("today, she's the first officer", "W:s34_snw_numberone"), ("on star trek: strange new worlds", "P:now"),
           ("and she's back as mystique", "W:s34_doomsday_mystique"), ("which opens in theaters", "W:s34_doomsday_title")]
E["35"] = [("in nineteen ninety-four, she was on a billboard", "T:1994|“Hello boys.”"), ("it's been voted", "P:then"),
           ("today, she lives in italy", "P:now"), ("and in july twenty twenty-six", "X:turin")]
E["36"] = [("she dropped out of college", "P:then"), ("then came acting", "T:NBC · 2003 – 2008|Las Vegas, five seasons"),
           ("today, she's an entrepreneur", "P:now"), ("her skincare brand", "O:yse"), ("and she hosts a podcast", "X:podcast_mic")]
E["37"] = [("in nineteen ninety-eight, she was named", "P:then"), ("the next year, vogue", "T:Vogue, 1999|The millennium cover"),
           ("then she landed one of the most lucrative", "T:Estée Lauder, 2001|One of the most lucrative beauty contracts"),
           ("now, she's still modeling", "P:now"), ("she's also been a design director", "X:watchmaker"), ("and she works on ocean conservation", "X:ocean_plastic")]
E["38"] = [("in nineteen ninety-eight, she stood", "W:s38_mcqueen_robots"), ("live, at an alexander mcqueen show", "W:s38_mcqueen_spray"),
           ("people still call it", "P:then"), ("she stepped back for years", "P:now"),
           ("and in the nineties, she had a co-host", "T:MTV|House of Style")]
E["39"] = [("she grew up in a scottish castle", "X:scottish_castle"), ("her grandfather was a famous", "T:Lord Lovat|WWII commando"),
           ("in the nineties, she was the face", "T:Bryan Ferry & Roxy Music|“More Than This” best-of cover · French Elle cover girl"),
           ("these days, she's an art dealer", "P:now"), ("with her own gallery", "O:gallery")]
E["40"] = [("she and shalom harlow", "P:then"), ("she had seventeen covers", "T:American Vogue|17 covers"),
           ("she went to hollywood", "T:What Lies Beneath (2000) · Hitch (2005)|Hollywood"), ("and she's been very open", "X:sunrise_walk"),
           ("today, she works on climate", "X:wind_turbines"), ("in twenty twenty-five, the united nations", "P:now")]
E["41"] = [("at twenty-one, she was named", "P:then"), ("she was one of the first plus-size models", "T:Gucci, 2000|One of the first plus-size models in a luxury campaign"),
           ("then she went back to school", "X:harvard_yard"), ("and today she works on causes", "P:now")]
E["42"] = [("at sixteen, she was on people's", "P:then"), ("in nineteen ninety-six, she was on six", "T:1996|Six magazine covers in one month"),
           ("then, in two thousand one", "X:hospital_exterior#1"), ("she was in a coma", "T:2001|Weeks in a coma · dozens of operations"),
           ("she came back", "W:s42_taylor_coolibar_face"), ("today, she lives in tennessee", "W:s42_taylor_coolibar"),
           ("and that september, she walked again", "P:now")]
E["43"] = [("she was modeling for revlon", "P:then"), ("then came the fifth element", "W:s43_fifth_title"), ("and leeloo made her a movie star", "W:s43_leeloo_b"),
           ("today, she's an action hero", "P:now"), ("six resident evil movies", "T:Resident Evil|Six movies"),
           ("and in twenty twenty-five alone", "T:2025|Three new films · In the Lost Lands (also producer)")]
E["44"] = [("she was the face of the late nineties", "P:then"), ("she met the dutch model", "T:1997 – 2000|Met Mark Vanderloo · married 1999 · split 2000"),
           ("she also had a part in the thomas crown affair", "T:1999|The Thomas Crown Affair"), ("these days, she's a mom", "X:milan"),
           ("and in twenty twenty-four, models.com", "P:now")]
E["45"] = [("as a child, she fled a civil war", "T:Wau, South Sudan|Fled a civil war as a child"), ("in nineteen ninety-five, a scout spotted her", "X:london_market"),
           ("two years later, mtv named her", "P:then"), ("today, she's an advocate for refugees", "P:now"),
           ("she wrote a memoir", "X:handbag")]
E["46"] = [("her grandfather was roald dahl", "X:old_books"), ("at eighteen, a chance meeting", "P:then"),
           ("today, she's an author", "P:now"), ("she's married to the jazz singer", "X:jazz_piano"), ("and they live in the english countryside", "X:english_countryside"),
           ("number forty-nine traded the runway for the racetrack", "X:racing_helmet")]
E["47"] = [("in nineteen ninety-eight, she was a guess girl", "P:then"), ("and if you watched mtv", "T:Backstreet Boys, “Everybody”, 1997|She's in the video"),
           ("then she went into business", "P:now"), ("in two thousand seven, she launched", "O:argan"), ("her face went from selling", "X:argan_coop")]
E["48"] = [("she was a guess girl at fifteen", "P:then"), ("and in nineteen ninety-nine, the mayors of france", "W:s48_marianne_unveil"),
           ("the national symbol", "W:s48_marianne_bust"), ("today, she's a serious actress", "P:now"),
           ("she was nominated for a cesar", "T:César nomination|For playing Brigitte Bardot"), ("and in twenty twenty-six", "W:s48_crime_title"),
           ("le crime du", "W:s48_crime_casta_a")]
E["49"] = [("in the late nineties, she was on the covers", "P:then"), ("then, in two thousand one", "T:2001|Met Mark Wahlberg · married 2009"),
           ("she stepped back from modeling", "X:florida_coast"), ("and these days she mostly stays", "P:now")]
E["50"] = [("she was one of britain's top models", "P:then"), ("then she traded the runway", "W:s50_topgear_car"),
           ("she set the fastest celebrity lap", "W:s50_topgear_helmet"), ("and the next year, she won a maserati race", "T:Maserati Trofeo, Italy|Won in only her third race"),
           ("today, she owns a country pub", "W:s50_halfmoon_bar"), ("in a sussex village", "P:now"),
           ("and in twenty twenty-four, she became a director", "X:showjumping")]
E["51"] = [("she was in australian vogue at fourteen", "P:then"), ("in two thousand nine, she married", "T:2009|Married Jim Clark, founder of Netscape"),
           ("and then, in twenty fifteen", "X:sailing_yacht"), ("comanche, the giant racing yacht", "W:s51_comanche_kristy"),
           ("it did it with a damaged rudder", "X:ocean_waves"), ("and she became the first female owner", "T:Sydney to Hobart, 2015|First female owner to win line honours"),
           ("from the cover of vogue", "P:now")]
E["52"] = [("so that's fifty forgotten supermodels", "GRID50"), ("a woman who built a billion-dollar brand", "P@03:now"),
           ("a first lady of france", "P@16:now"), ("a comeback on the cover of vogue", "P@21:now"), ("a marvel villain", "P@34:now"),
           ("and a yacht race winner", "P@51:now"), ("plus an art dealer", "T:And more|Art dealer · Racing driver · Refugee advocate · Flower entrepreneur"),
           ("the magazines moved on", "X:magazine_stack#1"),
           ("which one did you remember", "T:Comment below|Which one did you remember?"), ("and who did we miss", "T:|Who did we miss?"),
           ("i'm amuse", "ENDSCREEN")]

# Pexels queries (landscape video); X:key -> PXQ[key], picks PX[key] = candidate indices in order of use (filled after the sheet review)
PXQ = {"magazine_stack": "fashion magazines stack", "runway_lights": "fashion show runway lights", "furniture_showroom": "furniture showroom interior",
       "magazine_pages": "flipping magazine pages", "retro_tv": "retro television static", "camera_flashes": "camera flashes paparazzi",
       "manila_skyline": "manila skyline", "runway_walk": "model walking runway", "tv_studio": "television studio cameras", "socks": "socks",
       "home_goods": "home decor shop", "rv_interior": "motorhome interior", "santa_barbara": "santa barbara california", "lipstick": "lipstick makeup",
       "clothing_rack": "clothing rack boutique", "green_drink": "green smoothie", "doctor_office": "doctor office", "vintage_race_car": "vintage sports car racing",
       "makeup_artist": "makeup artist brush face", "quiet_home_window": "woman looking out window", "vinyl_record": "vinyl record player",
       "italian_lake": "lake como italy", "paris_street": "paris street", "film_set": "film set camera crew", "hospital_exterior": "hospital building exterior",
       "monaco_harbour": "monaco harbour", "stockholm": "stockholm city", "miami_beach_promenade": "miami ocean drive", "car_mechanic": "car mechanic garage",
       "flower_market": "flower market tulips", "paris_elysee": "paris champs elysees", "candle_light": "candle flame dark", "open_book": "open book pages",
       "film_camera": "photographer camera", "empty_runway": "empty catwalk fashion show", "gorilla": "gorilla", "jungle": "jungle rainforest", "prague": "prague city",
       "jewelry": "jewelry gold necklace", "makeup_compact": "makeup compact powder", "berlin_cafe": "berlin cafe", "quiet_lake": "calm lake morning",
       "tokyo_street": "tokyo street night", "dj_decks": "dj mixing decks", "san_francisco": "san francisco golden gate", "couture_dress": "dress on mannequin",
       "research_lab": "medical research laboratory", "turin": "turin italy", "podcast_mic": "podcast microphone", "watchmaker": "watchmaker workshop",
       "ocean_plastic": "plastic ocean beach cleanup", "scottish_castle": "scottish castle", "sunrise_walk": "walking sunrise", "wind_turbines": "wind turbines",
       "harvard_yard": "university campus autumn", "milan": "milan city", "london_market": "london market", "handbag": "leather handbag",
       "old_books": "old books library", "jazz_piano": "jazz piano", "english_countryside": "english countryside", "racing_helmet": "racing helmet",
       "argan_coop": "argan oil morocco", "florida_coast": "florida beach palm", "showjumping": "show jumping horse", "sailing_yacht": "racing yacht sailing",
       "ocean_waves": "stormy ocean waves"}
PX = {'magazine_stack': [1, 3], 'runway_lights': [2, 4], 'furniture_showroom': [0, 4], 'magazine_pages': [1, 3], 'retro_tv': [0], 'camera_flashes': [0, 3], 'manila_skyline': [5], 'runway_walk': [0, 2, 5], 'tv_studio': [1], 'socks': [4], 'home_goods': [4], 'rv_interior': [0], 'santa_barbara': [0], 'lipstick': [4], 'clothing_rack': [1], 'green_drink': [3], 'doctor_office': [1], 'vintage_race_car': [2], 'makeup_artist': [1], 'quiet_home_window': [4], 'vinyl_record': [1, 4], 'italian_lake': [4], 'paris_street': [3, 5], 'film_set': [0, 4, 1], 'hospital_exterior': [1, 4], 'monaco_harbour': [1], 'stockholm': [2], 'miami_beach_promenade': [0], 'car_mechanic': [2], 'flower_market': [1], 'paris_elysee': [2], 'candle_light': [5], 'open_book': [1], 'film_camera': [3], 'gorilla': [1], 'jungle': [2], 'prague': [0], 'jewelry': [2], 'makeup_compact': [2], 'berlin_cafe': [0], 'quiet_lake': [2], 'tokyo_street': [2], 'dj_decks': [4], 'san_francisco': [1], 'couture_dress': [4], 'research_lab': [0], 'turin': [1], 'podcast_mic': [3], 'watchmaker': [4], 'ocean_plastic': [5], 'scottish_castle': [2], 'sunrise_walk': [2], 'wind_turbines': [1], 'harvard_yard': [2], 'milan': [2], 'london_market': [0], 'handbag': [1], 'old_books': [1], 'jazz_piano': [1], 'english_countryside': [3], 'racing_helmet': [3], 'argan_coop': [3], 'florida_coast': [2], 'showjumping': [4], 'sailing_yacht': [1], 'ocean_waves': [0], 'empty_runway': [3, 2]}
# clip windows: usable range (s) and crop (x0,y0,x1,y1) baked at cut time (S2/S7: chyrons, logos, other people out)
WIN = {"s03_ireland_gma_a": dict(rng=(11.2, 17.4), crop=(0.05, 0.0, 0.92, 0.75)),  # Kathy close-up only (no wide 3-shot, no anchor, GMA bug cut)
       "s03_ireland_gma_b": dict(rng=(5.5, 12.4), crop=(0.05, 0.0, 0.92, 0.75)),
       "s16_first_ladies": dict(crop=(0.135, 0.11, 0.84, 1.0)), "s16_bruni_gown": dict(crop=(0.135, 0.11, 0.84, 1.0)), "s16_bruni_podium": dict(crop=(0.135, 0.11, 0.84, 1.0)), "s16_sarkozy_podium": dict(crop=(0.135, 0.11, 0.84, 1.0)),  # AP bug + pillarbox out
       "s34_snw_numberone": dict(rng=(1.4, 3.4), crop=(0.04, 0.15, 0.86, 0.79)),  # Romijn bridge shot, trailer bug cut
       "s48_marianne_bust": dict(rng=(0.0, 2.4), crop=(0.09, 0.0, 0.88, 0.86)), "s48_marianne_unveil": dict(crop=(0.09, 0.0, 0.88, 0.88)),  # ina.fr + credits out
       "s50_topgear_car": dict(crop=(0.07, 0.07, 1.0, 1.0)), "s50_topgear_helmet": dict(crop=(0.07, 0.07, 1.0, 1.0)),
       "s50_topgear_board": dict(crop=(0.07, 0.07, 1.0, 1.0))}  # BBC bug out
