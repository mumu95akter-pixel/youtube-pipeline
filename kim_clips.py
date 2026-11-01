"""Download + cut the Kim / Lewis Hamilton video clips LOCALLY (never run on Actions).

Each clip gets 0.5s handles on both sides and is saved as
public/clips/kim_scene_XX_NN.mp4.
Writes out/kim/clips.json for build + credits.

Usage:
    py kim_clips.py                  # download all missing
    py kim_clips.py clips/kim_scene_06_05.mp4   # re-download one file
"""
import json, os, sys
import yt_dlp
from yt_dlp.utils import DownloadError, download_range_func

H = 0.5   # handle seconds on each side
Y = "https://www.youtube.com/watch?v="

# (scene, youtube_id, start_s, end_s, verified, note)
# Scenes match the Kim script: scene_01 .. scene_07
# verified=1: video confirmed (title+channel+date); 0: link only guessed
C = [
    # scene_01: cold open
    (1, "wFy4Xczo9x4",  0,  8, 0, "Kim+Kanye meet Uganda president Oct 2018"),
    (1, "3ZbbL2ySDAo", 40,180, 1, "Jimmy Kimmel – scrub for 'not my book' (40-180s window)"),
    (1, "opsAbIaM610",  0, 20, 0, "Lewis Austin press 'My girlfriend's kids' + Halo"),

    # scene_02: the book
    (2, "8MoebYVbu14",  0, 15, 0, "Van Meter on Citizen Kim – five years"),
    (2, "3ZbbL2ySDAo", 75,100, 1, "Kimmel – 'a little scary, not my book; Kris I told you so'"),
    (2, "svcaoPcXho4",  0, 10, 0, "Backup: Kim discusses Citizen Kim biography"),
    (2, "P6wYFZ79cUo",  0, 10, 0, "News report b-roll 'bombshells'"),

    # scene_03: Uganda
    (3, "1rY6YQenI6A",  0, 10, 0, "BBC News – Kanye in Uganda 2018"),
    (3, "m4gjnPb0qt8",  0, 10, 0, "Kanye + Kim meet President Museveni"),
    (3, "F5lOIR_8fpo",  0,  8, 0, "Orphanage visit Uganda b-roll"),
    (3, "u66Q6SlxNtE",  0,  8, 0, "Nile safari atmosphere"),

    # scene_04: Kim's own words
    (4, "5wF4P7U89Z0",  0, 20, 0, "E! closet makeover – shoes scene"),
    (4, "VWhb9YJII5I",  0,  8, 0, "Kanye on KUWTK – she worries 'all day'"),

    # scene_05: critics
    (5, "FFj_q_tem1k",  0, 12, 0, "Met Gala 2022 – Marilyn Monroe dress arrival"),
    (5, "fLmn7RNxDvs",  0, 10, 0, "Kim responds to Marilyn dress backlash"),

    # scene_06: the word
    (6, "vCsXkmacrv0",  0,  6, 0, "Kim + Lewis Super Bowl LX"),
    (6, "0H-C5_zqnyQ",  0,  6, 0, "Lewis Tokyo night Ferrari ride with Kim"),
    (6, "2kmsMQNu2wo",  0, 10, 0, "Monaco presser – 'amazing to have her come'"),
    (6, "vTkOuzChjQY",  0,  6, 0, "Singapore paddock (YouTube Short, vertical)"),
    (6, "L2lE70mv_zU",  0, 30, 0, "Kim snubs Brundle 'OK so we're not talking today'"),
    (6, "opsAbIaM610",  0, 20, 0, "Lewis 'My girlfriend's kids' + dog Halo – MUST be Lewis voice"),
    (6, "xURWeH6GxAU",  0,  8, 0, "Chicago West cuddling Halo"),

    # scene_07: Mexico City close
    (7, "dPuJql2tLxM",  0, 10, 0, "All's Fair Season 2 trailer"),
    (7, "3ZbbL2ySDAo", 75, 85, 1, "Kimmel reuse – 'a little scary'"),
    (7, "2kmsMQNu2wo",  0,  6, 0, "Lewis smiling Monaco – 'she's happy about'"),
]

FMT = (
    "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]"
    "/bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
)


def fetch(vid, a, b, path):
    opts = dict(
        format=FMT,
        outtmpl=path[:-4] + ".%(ext)s",
        merge_output_format="mp4",
        download_ranges=download_range_func(None, [(a, b)]),
        force_keyframes_at_cuts=True,
        noplaylist=True,
        quiet=True,
        noprogress=True,
        no_warnings=True,
        overwrites=True,
    )
    with yt_dlp.YoutubeDL(opts) as y:
        return y.extract_info(Y + vid, download=True)


def main():
    only = set(sys.argv[1:])
    os.makedirs("public/clips", exist_ok=True)
    os.makedirs("out/kim", exist_ok=True)
    n = {}
    out = []
    for scene, vid, start, end, verified, note in C:
        n[scene] = n.get(scene, 0) + 1
        rel = f"clips/kim_scene_{scene:02d}_{n[scene]:02d}.mp4"
        path = os.path.join("public", rel)
        row = dict(scene=scene, id=vid, start=start, end=end,
                   verified=verified, note=note, file=rel,
                   cut=[max(0, start - H), end + H])
        if (not only or rel in only) and not os.path.exists(path):
            a, b = max(0, start - H), end + H
            print(f"-> {rel}  {vid}  {a:.1f}-{b:.1f}s", flush=True)
            try:
                info = fetch(vid, a, b, path)
                row["title"] = info.get("title")
                row["channel"] = info.get("channel") or info.get("uploader")
                row["source_page"] = info.get("webpage_url")
            except DownloadError as e:
                row["error"] = str(e)[:300]
                print(f"  FAILED: {row['error']}", flush=True)
        elif os.path.exists(path):
            print(f"  exists {rel}", flush=True)
        out.append(row)

    json.dump(out, open("out/kim/clips.json", "w"), indent=1)
    failed = [r for r in out if "error" in r]
    print(f"\nDone. {len(out)-len(failed)} clips ok, {len(failed)} failed.")
    if failed:
        for r in failed:
            print(f"  FAILED scene_{r['scene']:02d}_{C.index((r['scene'],r['id'],r['start'],r['end'],r['verified'],r['note']))+1:02d}: {r['error'][:80]}")


if __name__ == "__main__":
    main()
