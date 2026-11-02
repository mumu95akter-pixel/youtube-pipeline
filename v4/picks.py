import json
# slot -> candidate index picked by eye from contact sheets; score 2 exact, 1 related; reason for 1s
PICKS={"1":(5,2,""),"2":(1,1,"ABSTRACT"),"7":(3,1,"ABSTRACT"),"8":(2,1,"ABSTRACT"),"10":(3,2,""),"12b":(0,2,""),"13":(6,1,"no real camera-flash footage found after 2 query sets; night street photographer"),
"20":(1,2,""),"21":(5,2,""),"22":(2,2,""),"23":(2,2,""),"26":(0,2,""),"27":(6,1,"ABSTRACT"),"32":(5,1,"ABSTRACT"),"33":(0,2,""),
"34a":(6,2,""),"34b":(4,2,""),"35":(3,2,""),"38a":(0,2,""),"39":(0,1,"ABSTRACT"),"40":(0,2,""),"43":(3,2,""),"46":(5,1,"chair empty, outdoors"),"47":(0,2,""),"50":(1,1,"empty press table, no podium speaker"),"51":(5,2,""),"52":(0,2,""),
"53":(5,2,""),"54":(7,2,""),"55":(0,2,""),"58+59":(0,1,"red carpet stairs + photographer"),"60":(5,1,"phone in hand, not a call"),"62":(3,1,"generic businessman on phone, not named person"),
"64":(5,1,"ABSTRACT"),"65":(0,1,"metaphor for 'move on'"),"66+67":(1,2,""),"68":(3,2,""),"69+70":(1,1,"hands rolling/lifting a rug, no true lift-from-under shot"),"71":(5,1,"lifting a page corner"),"72b":(4,2,""),"73":(1,2,""),"74":(5,2,""),"75":(1,2,""),
"79":(2,2,""),"80":(5,2,""),"81":(0,1,"ABSTRACT"),"82+83b":(4,1,"ABSTRACT"),"84":(3,2,""),"85":(1,2,""),"86+87":(0,1,"magnifier = 'revealing'; 'gentle' half still to add"),"88":(1,2,""),
"94a":(0,2,""),"95a":(1,2,""),"96":(7,2,""),"97":(5,1,"ABSTRACT"),"98":(5,2,""),
"100":(0,1,"ABSTRACT"),"103":(0,2,""),"105":(0,2,""),"106":(0,2,""),"107":(3,2,""),"109":(2,2,""),"114":(1,2,""),"115b":(7,2,""),"116b":(1,2,""),"117":(0,1,"ABSTRACT"),"118":(1,2,""),"119":(2,2,""),"120":(0,2,""),"121":(0,1,"book pages in low light, not a closing shot"),
"122+123":(2,2,""),"124":(0,2,""),"125+126":(1,1,"rolling a carpet, no true pull-from-under shot"),"129":(1,2,"")}
