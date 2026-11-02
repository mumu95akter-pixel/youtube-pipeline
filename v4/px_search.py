import json, os, time, urllib.request, urllib.parse, sys
key=os.environ["PEXELS_API_KEY"]
slots=json.load(open("v4/slot_map.json"))
cache=json.load(open("v4/px_cache.json")) if os.path.exists("v4/px_cache.json") else {}
def search(q):
    if q in cache: return cache[q]
    u="https://api.pexels.com/videos/search?"+urllib.parse.urlencode({"query":q,"per_page":20,"orientation":"landscape","size":"large"})
    r=urllib.request.Request(u,headers={"Authorization":key,"User-Agent":"Mozilla/5.0"})
    d=json.load(urllib.request.urlopen(r,timeout=30)); time.sleep(0.4)
    out=[]
    for v in d.get("videos",[]):
        hd=[f for f in v["video_files"] if f.get("width") and f["width"]>=1920 and f["file_type"]=="video/mp4"]
        sd=sorted([f for f in v["video_files"] if f.get("width") and 640<=f["width"]<=1280 and f["file_type"]=="video/mp4"],key=lambda f:f["width"])
        if not hd: continue
        out.append({"id":v["id"],"url":v["url"],"dur":v["duration"],"user":v.get("user",{}).get("name",""),
          "pics":[p["picture"] for p in v.get("video_pictures",[])],"sd":sd[0]["link"] if sd else hd[0]["link"],
          "hd":max(hd,key=lambda f:f["width"])["link"],"fps":hd[0].get("fps")})
    cache[q]=out; json.dump(cache,open("v4/px_cache.json","w")); return out
res={}
for s in slots:
    if s["type"] not in("PX","ABS"): continue
    c=search(s["query"])
    ok=[v for v in c if v["dur"]>=s["need"]+0.3]
    res[s["slot"]]={"q":s["query"],"cands":ok[:8],"total":len(c)}
    print(s["slot"],s["query"],"->",len(c),"found",len(ok),"long enough",flush=True)
json.dump(res,open("v4/px_cands.json","w"))
