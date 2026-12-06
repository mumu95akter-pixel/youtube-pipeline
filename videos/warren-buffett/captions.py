"""Long sources: YouTube auto-captions (json3) only to LOCATE the right minutes; exact word times then come from
faster-whisper on those windows (clipasr_win.py). -> out/warren-buffett/captions/<id>.txt  '[sec] text' per line."""
import json, os, glob, yt_dlp
S = open("videos/warren-buffett/.scratch").read().strip(); D = f"{S}/cap"; O = "out/warren-buffett/captions"
os.makedirs(D, exist_ok=True); os.makedirs(O, exist_ok=True)
for v in ["AKx5yxyMB3E", "IouSy8FQm8Y", "pgG8RIt7nXo", "7NCpOfswLmk", "KRGnBNlqc-M", "EUj0nCxVmpQ"]:
    if os.path.exists(f"{O}/{v}.txt"): continue
    o = dict(quiet=True, no_warnings=True, skip_download=True, writeautomaticsub=True, writesubtitles=True, subtitleslangs=["en", "en-orig", "en-US"], subtitlesformat="json3", outtmpl=f"{D}/{v}.%(ext)s")
    try:
        with yt_dlp.YoutubeDL(o) as y: y.download(["https://www.youtube.com/watch?v=" + v])
        f = sorted(glob.glob(f"{D}/{v}*.json3"))
        if not f: print("NOCAP", v); continue
        ev = json.load(open(f[0], encoding="utf-8"))["events"]; lines = []
        for e in ev:
            t = "".join(s.get("utf8", "") for s in e.get("segs", []) or []).strip().replace("\n", " ")
            if t: lines.append(f"[{e['tStartMs']/1000:.1f}] {t}")
        open(f"{O}/{v}.txt", "w", encoding="utf-8").write("\n".join(lines)); print("CAP", v, len(lines))
    except Exception as e: print("FAIL", v, str(e)[:150])
