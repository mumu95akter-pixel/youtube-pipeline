"""yt-dlp metadata (no download) for every candidate clip -> out/jaden-smith/clipmeta.json"""
import json, yt_dlp
from concurrent.futures import ThreadPoolExecutor
IDS = {"01":["u1_EvuzJKK0","qkASUkSvnSo","sHjGodOpPrs","n9YS277tWb4"],
"02":["qbN_trzWJ1M","8TagJ4RjWaQ","R0NqydSer5I","s_Ym0g0Dgqc","5HXFE1ndKDE"],
"03":["r7isb4Cu6Xc","K-hZDIFYnXI","XY8amUImEu0","G6f0w5BRasw","_Z5-P9v3F8w"],
"04":["Exq0jyvpSg8","CZIt20emgLY","4KICpbB5YQY","Aq7wGdITcz0"],
"05":["dIcgyj1F9ms","L8SDaFtfP00","85a3YnnulFE","OeRXpKncsUs"],
"06":["cmc8q2dcIMs","VZsBRynPXHY","upEzjd_yYtY","SRlQ3CFUjAU","-S6Vshz8Q4I"],
"07":["RO28w_lO0hk","xCQAOOy1KHE","mgbKGyNro_k","nQB9QTH85lo","myjEoDypUD8","j8Iub-Xkkr4"],
"08":["vVBfQ2Co2TE","SpEYIoUNcP0","YtN4Yn4f7-4","F51dWvqxWxE","n91X6MUvHq0"]}
def meta(v):
    try:
        with yt_dlp.YoutubeDL(dict(quiet=True, no_warnings=True, skip_download=True)) as y:
            i = y.extract_info("https://www.youtube.com/watch?v="+v, download=False)
        hs = sorted({f.get("height") for f in i["formats"] if f.get("height")})
        return dict(id=v, title=i["title"], channel=i.get("channel"), dur=i.get("duration"), date=i.get("upload_date"), maxh=hs[-1] if hs else None,
                    w=i.get("width"), h=i.get("height"), auto=bool(i.get("automatic_captions")), desc=(i.get("description") or "")[:300])
    except Exception as e: return dict(id=v, error=str(e)[:160])
flat = [(s,v) for s,vs in IDS.items() for v in vs]
with ThreadPoolExecutor(6) as ex: res = list(ex.map(lambda sv: meta(sv[1]), flat))
out = []
for (s,v),r in zip(flat,res):
    r["scene"]=s; out.append(r)
    print(s, v, r.get("error") or f'{r["dur"]}s {r["date"]} {r["w"]}x{r["h"]} max{r["maxh"]} [{r["channel"]}] {r["title"]}', flush=True)
json.dump(out, open("out/jaden-smith/clipmeta.json","w"), indent=1)
