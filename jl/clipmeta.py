"""yt-dlp metadata (no download) for every candidate clip -> out/jennifer-lawrence/clipmeta.json"""
import json, yt_dlp
from concurrent.futures import ThreadPoolExecutor
IDS = {"01":["2tQAn24dPSo","Y8F6aSNLVG4","CKVOb76sAGw","y8TgVRj1NFY","uyccaU5iwr0"],"02":["AhV86c98nhA"],
"03":["DtwioaILJSU","L_TJEH4oG0A"],"04":["kXa_udMniS8","9nSbYUzj7a8","2Ayh8EM_oI8","9Eef92PhOxY"],"05":["5mawhRzcTIg"],
"06":["q-sRu06UNpA","_aOxoLRGbX8","3J-i0Jq59lU","Mn5QufVPjm0"],"07":["RPzuveu3kQg","7w53jUNaGjY","AUYlrG3xxAU"],
"08":["DGb8k_fS_BI","ce5l0CaqwYI","fokIMK9LymY","zEvpA9dKh0I","abeU8hHdqp8"],"09":["TjL8XHf6QEs","YIisWMF7T7Y","IRFxk-lyFYE","-atKHcWumA4","CZjyxwSRDPc"],
"10":["v8OohdfIxU0","q90rSiC3aK8"],"11":["LQlpET-qTBY","7u3d-072lWU"],"12":["IzuhQqEFUBQ","6oZSH_3kqVg"],
"13":["DgqJjIui0YE","jhNvFxENkV4","W1HnnzmKmII"],"14":["zFkMO7bIb8U","kSzo9Sasw8w"],"15":["RdFaNEmjqKE","dk2IrSbsRkk","U_50PsPqLyY"],
"16":["WDU7zLAd2-U","oiSINfvMuWY","9MLwBhmAa_U","re41CiL4ayI","PC_McqweUyY"]}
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
    print(s, v, r.get("error") or f'{r["dur"]}s {r["date"]} {r["w"]}x{r["h"]} [{r["channel"]}] {r["title"]}', flush=True)
json.dump(out, open("out/jennifer-lawrence/clipmeta.json","w"), indent=1)
