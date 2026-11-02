import json, os, sys, glob, subprocess, urllib.request, html
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,"v4")
from picks import PICKS
S=sys.argv[1]; FR="v4/review/f"; os.makedirs(FR,exist_ok=True); os.makedirs(f"{S}/px",exist_ok=True)
slots=json.load(open("v4/slot_map.json")); cands=json.load(open("v4/px_cands.json"))
# Kimmel verified moments (ASR of full video 3ZbbL2ySDAo): file, in, out (relative to section file), source time
KIM={"11":(f"{S}/kim/kimmel_224-228.mp4",0.6,3.4,"3ZbbL2ySDAo 224.6-227.4 (Kim: 'There's a book.' at 225.2s)"),
     "28":(f"{S}/kim/kimmel_246-252.mp4",0.8,5.4,"3ZbbL2ySDAo 246.8-251.4 ('it's a little scary, because it's not my book' 246.9-251.3, VERIFIED)"),
     "29":(f"{S}/kim/kimmel_300-305.mp4",1.0,4.2,"3ZbbL2ySDAo 301.0-304.2 ('I know, probably a bad decision' 301.7-303.7, VERIFIED)")}
def ff(src,t,out):
    subprocess.run(["ffmpeg","-y","-v","error","-ss",f"{t:.2f}","-i",src,"-frames:v","1","-vf","scale=320:-1",out],check=False)
def dl(a):
    sid,v=a; p=f"{S}/px/{v['id']}.mp4"
    if not os.path.exists(p):
        try: open(p,"wb").write(urllib.request.urlopen(urllib.request.Request(v["sd"],headers={"User-Agent":"Mozilla/5.0"}),timeout=120).read())
        except Exception as e: print("DL FAIL",sid,e)
    return p
jobs=[(s["slot"],cands[s["slot"]]["cands"][PICKS[s["slot"]][0]]) for s in slots if s["type"] in("PX","ABS")]
with ThreadPoolExecutor(6) as ex: paths=list(ex.map(dl,jobs))
pxfile={j[0]:(p,j[1]) for j,p in zip(jobs,paths)}
def photo(tag):
    sc,n=tag[1:3],tag[4:6]
    g=glob.glob(f"public/assets/kim/scene-{sc}/img-{n}.*"); return g[0] if g else None
rows=[]
for s in slots:
    k=s["slot"]; fr=[]; src=""
    if s["type"] in("PX","ABS"):
        p,v=pxfile[k]; need=min(s["need"],v["dur"]); src=f"Pexels #{v['id']} by {v['user']} ({v['url']}) dur {v['dur']}s, use 0.0-{s['need']}s"
        for i,t in enumerate([0.1,need/2,max(0.1,need-0.2)]):
            o=f"{FR}/{k.replace('+','_')}_{i}.jpg"; ff(p,t,o); fr.append(o)
    elif s["type"]=="CLIP":
        if k in KIM:
            f,a,b,src=KIM[k]; src+=f" [{f.split('/')[-1]}]"
            for i,t in enumerate([a,(a+b)/2,b-0.1]):
                o=f"{FR}/{k}_{i}.jpg"; ff(f,t,o); fr.append(o)
        elif s["asset"].startswith("YT "):
            yid,rng=s["asset"][3:].split("|"); a,b=[float(x) for x in rng.split("-")]; f=f"{S}/yc/{yid}.webm"; src=f"YouTube {yid} {a}-{b}s (360p scratch copy for frame check; final = 1080p download, re-encoded)"
            for i,tt in enumerate([a,(a+b)/2,b-0.1]):
                o=f"{FR}/{k.replace('+','_')}_{i}.jpg"; ff(f,tt,o); fr.append(o)
        elif s["asset"].startswith("k3_"):
            name,rng=s["asset"].split("|"); a,b=[float(x) for x in rng.split("-")]; f=f"public/clips/{name}.mp4"; src=f"existing {f} {a}-{b}s (V3 file, must be re-transcoded to 30fps CFR)"
            for i,t in enumerate([a,(a+b)/2,b-0.1]):
                o=f"{FR}/{k.replace('+','_')}_{i}.jpg"; ff(f,t,o); fr.append(o)
        else: src="NOT DOWNLOADED YET: "+s["asset"]
    elif s["type"]=="PHOTO":
        p=("v4/assets/"+s["asset"].split()[1]+".jpg") if s["asset"].startswith("IMG ") else photo(s["asset"].split()[0]); src=f"local photo {p}"
        if p:
            from PIL import Image
            im=Image.open(p).convert("RGB"); im.thumbnail((320,200)); o=f"{FR}/{k.replace('+','_')}_0.jpg"; im.save(o); fr=[o]
    rows.append((s,fr,src))
json.dump([{"slot":s["slot"],"frames":fr,"src":src} for s,fr,src in rows],open("v4/review/rows.json","w"))
print("rows",len(rows))
