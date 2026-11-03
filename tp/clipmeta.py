import json, yt_dlp
from concurrent.futures import ThreadPoolExecutor
IDS = {"01":["5WfD4uBuPQc"],"02":["RQDHUfnNXaY","hG6kUnVsA8U","MDknZ28xVCA","Qssptk1sUyw","ppS4CmKS7J0"],"03":["xgQH7uLuLjY"],
"05":["0Ft73A7TrQk","3oT1fi4TCaw","GGWjUYWatTo"],"06":["UwnTHH8Sdbs","LDsVVBnBurw","I29G2M285iA","9EtvuDregyg"],"07":["MQ-bBhHEs5E","BrF8Uy2Y39c"],
"08":["tmkVo33a9LQ"],"09":["sHZlvDWnWx8","hH0XvU5l0vw"],"11":["pzoMRp0OUhs","VvJT08Lx90M","nrhZVMb6yVk","l7OkLwWDlJ4"]}
def meta(v):
    try:
        with yt_dlp.YoutubeDL(dict(quiet=True, no_warnings=True, skip_download=True)) as y:
            i = y.extract_info("https://www.youtube.com/watch?v="+v, download=False)
        hs = sorted({f.get("height") for f in i["formats"] if f.get("height")})
        return dict(id=v, title=i["title"], channel=i.get("channel"), dur=i.get("duration"), date=i.get("upload_date"), maxh=hs[-1] if hs else None,
                    subs=bool(i.get("subtitles")), auto=bool(i.get("automatic_captions")), desc=(i.get("description") or "")[:300])
    except Exception as e: return dict(id=v, error=str(e)[:160])
flat = [(s,v) for s,vs in IDS.items() for v in vs]
with ThreadPoolExecutor(6) as ex: res = list(ex.map(lambda sv: meta(sv[1]), flat))
out = []
for (s,v),r in zip(flat,res):
    r["scene"]=s; out.append(r)
    print(s, v, r.get("error") or f'{r["dur"]}s {r["date"]} {r["maxh"]}p [{r["channel"]}] {r["title"]}', flush=True)
json.dump(out, open("out/trump-plaza/clipmeta.json","w"), indent=1)
