"""Chosen candidate per slot anchor (overrides the spec's placeholder asset). Applied by build_slots.py."""
P = {
# --- Jennifer Lawrence ---
"16-04": "img:jl_oscars2013_2", "01-06": "img:jl_2023_1", "19-11": "img:jl_2023_7",
"14-22": "img:jl_2017_8", "06-27": "img:jl_2025_2", "16-19": "img:newyorker_jl_4", "15-22": "img:jl_2026_8", "16-36": "img:jl_2026_9", "01-01": "img:cut_cover_2", "19-01": "img:cut_cover_2", "12-19": "yt:2tQAn24dPSo@21.0",
"16-09": "img:interview_mag_5", "16-16": "img:newyorker_jl_8", "16-06+and those heavy": "img:slp_poster_1",
# --- others ---
"12-05": "img:megyn_show_3",
"03-02": "img:grey_1987_9", "03-03+In 1987,": "img:dd_poster_6", "03-09": "img:grey_90s_0",
"03-13": "img:grey_90s_1", "03-17": "img:grey_2022_4", "03-22": "img:grey_2022_9", 
"04-02": "img:montag_2008_0", "04-10": "img:people_2010_0", "04-13": "img:people_2010_9", "04-22": "img:montag_later_8",
"05-03": "img:hadid_2015_3", "05-04+And three years": "img:hadid_2019_0", "05-09": "img:hadid_2019_7", "05-06": "img:hadid_vogue_1",
"06-01": "img:khloe_2021_6", "06-09": "img:khloe_2021_5", "06-05": "img:kuwtk_reunion_7", "06-11": "img:fox_2024b_1", 
"07-01": "img:teigen_2021b_9", "08-05+Courteney Cox": "img:cox_friends_4", "08-07": "img:cox_2017b_7", "08-12": "img:griffith_80s_1", "08-13": "img:griffith_2017_6",
"08-16": "img:davis_satc_3", "09-01": "img:ariana_2023_8", "09-04": "img:ariana_2023b_6", "09-07": "img:cowell_2022_6", "08-25+But not everyone": "img:cowell_2022_3",
"09-16": "img:kylie_2015_5", "09-20": "img:kylie_2018_5",
"10-01": "img:linda_90s_3", "10-02": "img:linda_cover90s_5", "10-07": "img:linda_cover90s_1", "10-09": "img:linda_cover90s_3", 
"10-24": "img:linda_cover90s_6", "10-09": "img:linda_cover90s_3", "10-28+this is the version": "img:linda_bv2022_7", "10-20": "img:linda_bv2022_0", "10-05": "img:coolsculpt_6",
"11-05": "img:zell_bj_1", "11-07": "img:zell_2014_0", "11-15": "img:zell_2020_1",
"12-02": "img:moriarty_starlight_3", "12-15": "img:moriarty_0",
"13-01": "img:efron_2019_3", "14-03": "img:madonna_grammys_5", "14-10": "img:madonna_grammys_0",
"14-14+Nicole Kidman": "img:kidman_2007_7", "14-17": "img:kidman_2011_0",
"15-03": "img:ryan_1989_2", "15-05+That crinkly": "img:ryan_1989_4", "15-08": "img:ryan_2023_4",
"08-18": "img:davis_2023b_6",
# --- Pexels ---
"01-26": "px:phone_scroll#0", "07-11": "px:phone_scroll#5", "14-04": "px:phone_scroll#6", "19-10": "px:phone_scroll#4", "19-16": "px:phone_scroll#1",
"02-13": "px:camera_flash#1", "10-16": "px:camera_flash#4", "01-14": "px:photo_spread#3",
"02-15": "px:camera_lens#2", "14-01": "px:camera_lens#1", "02-18": "px:telephoto#7", "02-09": "px:netherlands#0",
"05-18": "px:magazine_rack#0", "06-25": "px:magazine_rack#7", "18-27": "px:mirror#7", "19-19": "px:mirror#1",
"06-21": "px:phone_comments#4", "15-06+For years,": "px:phone_comments#0",
"13-07": "px:granite_fountain#0", "02-28": "px:file_folders#0", "07-17": "px:file_folders#2", "10-30": "px:file_folders#1", "14-23": "px:file_folders#7",
"02-22": "px:clinic#2", "13-16": "px:clinic#3", "02-23": "px:documents#5", "14-02+and about denials": "px:documents#0",
"02-02": "px:magazine_flip#1", "02-14": "px:tv_screen#3", "03-11": "px:surgery_lights#4", "08-02": "px:syringe#1",
"11-12": "px:typewriter#4", "12-16+and you don't": "px:calendar#7", "12-18": "px:laptop_news#6", "13-06": "px:socks_floor#1",
"16-39": "px:makeup_brushes#1", "17-17": "px:retouch#0",
"18-22": "px:university_uk#3", 
}
# graphics that embed a photo (file pages, claim pages, comparison cards): gfx family -> image key
GFX_PHOTO = {"grey": "dd_still_2", "montag": "montag_later_1", "hadid": "hadid_2015_8", "khloe": "khloe_2021_0", "fox": "fox_2009_3", "teigen": "teigen_2021_9",
             "cox": "cox_friends_9", "griffith": "griffith_2017_2", "davis": "davis_satc_0", "ariana": "ariana_2023_3", "cowell": "cowell_2022_7", "kylie": "kylie_2015_7",
             "zell": "zell_2014_3", "moriarty": "moriarty_7", "efron": "efron_2019_5", "madonna": "madonna_grammys_3", "kidman": "kidman_2011_4",
             "ryan": "ryan_1989_0", "jl": "newyorker_jl_0", "viral": "moriarty_viral_2", "linda": "linda_cover90s_0"}
FEATURES = ["dd_still_6", "zell_bj_2", "ryan_1989_1", "hadid_2015_4", "jl_oscars2013_6", "chd_logo_1", "ryan_wh_0", "ryan_sis_1", "ryan_ygm_1"]  # photos used inside graphics
# file pages are re-shown as callbacks in 08-21, 15 stamp grid, 17 verdict and 19 close (R7 b-style callbacks of the same graphic)
