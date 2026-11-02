import json, os, sys, urllib.request, io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
S=sys.argv[1]
c=json.load(open("v4/px_cands.json"))
def get(url):
    try:
        return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=30).read())).convert("RGB")
    except Exception: return None
jobs=[]
for sid,r in c.items():
    for i,v in enumerate(r["cands"]):
        p=v["pics"]; v["mid"]=p[len(p)//2] if p else None
        jobs.append((sid,i,v["mid"]))
with ThreadPoolExecutor(8) as ex: imgs=list(ex.map(lambda j:get(j[2]) if j[2] else None,jobs))
th={(j[0],j[1]):im for j,im in zip(jobs,imgs)}
ids=[k for k in c if k in ("13","121","69+70","125+126","86+87a","86+87b")]; W,H=240,135; per=5
for g in range(0,len(ids),per):
    grp=ids[g:g+per]; im=Image.new("RGB",(8*W,len(grp)*(H+18)),(15,15,15)); d=ImageDraw.Draw(im)
    for r,sid in enumerate(grp):
        d.text((2,r*(H+18)+2),f"SLOT {sid}: {c[sid]['q']}  (need {next(s for s in json.load(open('v4/slot_map.json')) if s['slot']==sid)['need']}s)",fill=(255,255,0))
        for i in range(8):
            t=th.get((sid,i))
            if t: t.thumbnail((W,H)); im.paste(t,(i*W,r*(H+18)+16))
            d.text((i*W+3,r*(H+18)+18),str(i),fill=(0,255,0))
    im.save(f"{S}/th/redo2_{g//per:02d}.jpg",quality=78)
json.dump(c,open("v4/px_cands.json","w"))
print(len(ids),"slots",(len(ids)+per-1)//per,"sheets")
