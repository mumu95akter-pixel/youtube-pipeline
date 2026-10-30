"""Download + cut the Patrick Stewart tribute clips LOCALLY (never run on Actions).

Each clip gets 0.5s handles on both sides and is saved as public/clips/scene_XX_NN.mp4.
Writes out/stewart/clips.json (file, source url, in/out, handle, flags) for the build + credits.
"""
import json, os, sys
import yt_dlp
from yt_dlp.utils import DownloadError, download_range_func

H = 0.5
Y = "https://www.youtube.com/watch?v="
# (scene, id, start, end, verified, fan, note)
C = [
 (1,"Tr9_PyBO4_s",0,10,1,0,"Sky News breaking: Patrick Stewart has died at 86"),
 (1,"ra__0R8gEK8",18,23,1,0,"NBC: Captain Jean-Luc Picard... MAKE IT SO"),
 (1,"VNxwlx6etXI",31,41,1,0,"X-Men (2000) trailer: I'm Professor Charles Xavier"),
 (1,"Ok3ok-stP7w",62,70,1,0,"ITV: on stage, What a piece of work is man"),
 (2,"4AgDhM9iay8",1,13,1,0,"CBS: died in LA, brief and poignant journey"),
 (2,"ra__0R8gEK8",81,91,1,0,"NBC: passed away Wednesday at his home in LA"),
 (3,"Ok3ok-stP7w",98,110,1,0,"ITV: born in Mirfield 1940, father back from war"),
 (3,"TqFaiVNuy1k",194,204,1,1,"Comicpalooza: my father was suffering from shell shock"),
 (3,"TqFaiVNuy1k",286,294,1,1,"Refuge for my mother, Combat Stress for my father"),
 (3,"ra__0R8gEK8",42,51,1,0,"NBC: English teacher introduced him to Shakespeare"),
 (4,"Ok3ok-stP7w",116,126,1,0,"ITV: when I went to drama school at 17"),
 (4,"pXOK-ZVJMaU",54,62,1,0,"Parkinson: bald at 19"),
 (4,"EjW2buoDsBI",46,56,1,0,"Team Coco: I lost it so quickly"),
 (4,"DQitil-SLgc",77,87,1,0,"BBC: I never had stage fright"),
 (5,"pXOK-ZVJMaU",11,28,1,0,"Parkinson: Roddenberry (optional)"),
 (5,"Ok3ok-stP7w",312,322,1,0,"ITV: McKellen said don't go Hollywood"),
 (5,"DQitil-SLgc",25,36,1,0,"BBC: Captain's log, didn't unpack"),
 (5,"PTu1FX1rOFQ",6,16,1,0,"Graham Norton: I did audition four times"),
 (5,"PTu1FX1rOFQ",120,131,1,0,"Graham Norton: you've got it, without the wig"),
 (6,"jeo3ISj8DaQ",0,6,1,1,"TNG: Make it so, Number One"),
 (6,"uSvJaYxRoB4",0,7,0,1,"the facepalm"),
 (6,"B3NJ49VyjDs",28,33,1,0,"First Contact trailer: Set a course for Earth"),
 (6,"B3NJ49VyjDs",72,79,1,0,"First Contact trailer: The line must be drawn here"),
 (7,"VNxwlx6etXI",40,48,1,0,"X-Men trailer: I built this school"),
 (7,"hu0tYjv8mE8",0,9,1,0,"TBS American Dad: Bullock"),
 (8,"Tr9_PyBO4_s",54,60,1,0,"Sky: two Olivier Awards and a Grammy"),
 (8,"XT3sVsje1Ps",6,16,1,0,"AP 2010: an unexpected honour"),
 (9,"RnHBUzfrRfs",40,50,1,0,"TimesTalks: shared a dressing room for 22 weeks"),
 (9,"C-OnrR6hB3c",16,25,1,0,"Broadway.com: Godot and No Man's Land"),
 (9,"DQitil-SLgc",143,152,1,0,"BBC: Godot on stage"),
 (9,"C-OnrR6hB3c",232,239,1,0,"McKellen: he's a rock"),
 (9,"zWdUlFCESeY",1817,1827,1,0,"Frakes: officiated by Sir Ian McKellen"),
 (10,"wo2V1cSVj-w",17,24,1,0,"Picard S3 teaser"),
 (10,"E3YGPtwJo8k",46,56,1,0,"Graham Norton lockdown: Sonnet 17"),
 (10,"pyZI5oM6hWk",0,9,1,0,"The Sheep Detectives trailer"),
 (10,"kH1XlwHQv9o",6,21,1,0,"Marvel: The X-Men Will Return"),
 (10,"DQitil-SLgc",152,161,1,0,"BBC: his screen farewell"),
 (11,"DQitil-SLgc",0,14,1,0,"BBC: industry tributes, RSC colossus"),
 (11,"JbYUxvpRpMI",68,79,1,0,"E!: Jackman quote"),
 (11,"JbYUxvpRpMI",15,24,1,0,"E!: Shatner quote"),
 (12,"TqFaiVNuy1k",161,171,1,1,"I do what I do in my mother's name"),
 (12,"Tr9_PyBO4_s",21,34,1,0,"Sky: in lieu of flowers"),
]
# unverified picks: full-length previews are handled by stewart_preview step; (scene,id,start,end) filled after preview
UNVERIFIED = json.load(open("out/stewart/picks.json")) if os.path.exists("out/stewart/picks.json") else []
FMT = "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"

def fetch(vid, a, b, path):
    opts = dict(format=FMT, outtmpl=path[:-4]+".%(ext)s", merge_output_format="mp4",
        download_ranges=download_range_func(None, [(a, b)]), force_keyframes_at_cuts=True,
        noplaylist=True, quiet=True, noprogress=True, no_warnings=True, overwrites=True)
    with yt_dlp.YoutubeDL(opts) as y:
        return y.extract_info(Y+vid, download=True)

def main():
    only = set(sys.argv[1:])
    rows = [dict(scene=s,id=i,start=a,end=b,verified=v,fan=f,note=n) for s,i,a,b,v,f,n in C] + UNVERIFIED
    n = {}
    out = []
    for r in rows:
        n[r["scene"]] = n.get(r["scene"], 0) + 1
        rel = f"clips/scene_{r['scene']:02d}_{n[r['scene']]:02d}.mp4"
        r["file"] = rel
        a, b = max(0, r["start"]-H), r["end"]+H
        r["cut"] = [a, b]
        path = os.path.join("public", rel)
        if (not only or rel in only) and not os.path.exists(path):
            print("->", rel, r["id"], a, b, flush=True)
            try:
                info = fetch(r["id"], a, b, path)
                r["title"], r["channel"] = info.get("title"), info.get("channel") or info.get("uploader")
            except DownloadError as e:
                r["error"] = str(e)[:200]; print("  FAILED", r["error"], flush=True)
        out.append(r)
    json.dump(out, open("out/stewart/clips.json","w"), indent=1)
if __name__ == "__main__":
    main()
