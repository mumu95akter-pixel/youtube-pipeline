import sys, os, io, json, urllib.request, hashlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
from ddgs import DDGS
S=sys.argv[1]; D=f"{S}/img"
BAD=("alamy","shutterstock","gettyimages","istockphoto","dreamstime","depositphotos","123rf","stock.adobe","vecteezy","bigstock","pond5","agefotostock","alamyimages","ytimg","i.ytimg")
Q={"farjam":"Farnaz Farjam executive producer Keeping Up With the Kardashians",
"vmas2007":"Kim Kardashian 2007 MTV VMAs red carpet",
"vogue2019":"Kim Kardashian Vogue 2019 Jonathan Van Meter cover story",
"nymag":"Jonathan Van Meter Kim Kardashian New York magazine 2019",
"vanmeter":"Jonathan Van Meter author portrait",
"tmz":"TMZ Lewis Hamilton Kim Kardashian Mexico City",
"lewismx":"Lewis Hamilton Ferrari Mexico City Grand Prix 2026 paddock",
"mjcorey":"MJ Corey author Deconstructing the Kardashians portrait",
"aspen":"Kim Kardashian Lewis Hamilton Aspen New Year's Eve",
"superbowl":"Kim Kardashian Lewis Hamilton Super Bowl 2026",
"monaco":"Kim Kardashian Lewis Hamilton Monaco Grand Prix 2026",
"tokyo":"Kim Kardashian Lewis Hamilton Tokyo Ferrari",
"idaho":"Kim Kardashian Idaho trip kids 2026",
"instagram":"Kim Kardashian Instagram post Lewis Hamilton",
"brundle":"Martin Brundle Sky Sports F1 grid walk Kim Kardashian Monaco"}
def get(u):
    try:
        b=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=20).read()
        if len(b)>12e6: return None
        im=Image.open(io.BytesIO(b)).convert("RGB"); return im if im.width>=800 and im.height>=500 else None
    except Exception: return None
meta={}
for k,q in Q.items():
    try: res=list(DDGS().images(q,max_results=14))
    except Exception as e: print(k,"search fail",e); continue
    res=[r for r in res if not any(b in (r.get("image","")+r.get("url","")).lower() for b in BAD)]
    with ThreadPoolExecutor(6) as ex: ims=list(ex.map(lambda r:get(r["image"]),res))
    ok=[(r,im) for r,im in zip(res,ims) if im][:8]
    meta[k]=[]
    sheet=Image.new("RGB",(8*240,150),(15,15,15)); d=ImageDraw.Draw(sheet)
    for i,(r,im) in enumerate(ok):
        p=f"{D}/{k}_{i}.jpg"; im.save(p,quality=88); meta[k].append({"file":p,"src":r.get("url"),"img":r.get("image"),"title":r.get("title"),"w":im.width,"h":im.height})
        t=im.copy(); t.thumbnail((236,130)); sheet.paste(t,(i*240,16)); d.text((i*240+3,2),f"{k}[{i}] {im.width}x{im.height}",fill=(255,255,0))
    sheet.save(f"{D}/sheet_{k}.jpg",quality=75); print(k,len(ok),"ok",flush=True)
json.dump(meta,open("v4/img_cands.json","w"),indent=1)
