import json, sys, re
sys.path.insert(0, "v4")
from slot_spec import SPEC, FIX
words = json.load(open("public/data/vo_words.json"))["words"]
beats = json.load(open("out/kim/v4/beats.json"))
def bwords(b): return [w for w in words if abs(w["start"]-b["start"])<0.001 or (w["start"]>=b["start"]-0.001 and w["end"]<=b["end"]+0.001)]
def fix(t):
    for k,v in FIX.items(): t=t.replace(k,v)
    return t
slots=[]
for key,segs in SPEC.items():
    ids=[int(x) for x in key.split("+")]
    bs=[b for b in beats if b["slot"] in ids]
    ws=[]
    for b in bs: ws+=bwords(b)
    start,end=ws[0]["start"],ws[-1]["end"]
    # split points
    idxs=[0]
    for s in segs[1:]:
        fw=s[0].lower(); j=next((i for i,w in enumerate(ws) if i>0 and re.sub(r"[^a-z0-9']","",w["word"].lower())==fw and i>idxs[-1]),None)
        if j is None: print("SPLIT NOT FOUND",key,fw,[w["word"] for w in ws]); j=len(ws)//2
        idxs.append(j)
    idxs.append(len(ws))
    for n,s in enumerate(segs):
        part=ws[idxs[n]:idxs[n+1]]
        t0=part[0]["start"]
        # visual cuts in on its first word, lasts until next slot's first word (set later)
        slots.append({"slot":key if len(segs)==1 else key+"abc"[n],"beat":key,"start":t0,"end":part[-1]["end"],
          "text":fix(" ".join(w["word"] for w in part)),"type":s[1],"see":s[2],"query":s[3] if s[1] in("PX","ABS") else "",
          "asset":s[3] if s[1] in("CLIP","PHOTO") else "","note":s[4]})
slots.sort(key=lambda s:s["start"])
for i,s in enumerate(slots):  # visual holds until next slot's first word (VO gaps stay on current visual, <=1s)
    s["show_until"]=slots[i+1]["start"] if i+1<len(slots) else s["end"]
    s["need"]=round(s["show_until"]-s["start"],2)
json.dump(slots,open("v4/slot_map.json","w"),indent=1)
need=[s for s in slots if s["type"] in("PX","ABS")]
print(len(slots),"slots;",len(need),"Pexels;",sum(1 for s in slots if s["type"]=="ABS"),"abstract;",
 "ABS runtime",round(sum(s["need"] for s in slots if s["type"]=="ABS"),1),"s of",round(slots[-1]["show_until"],1))
print("longest need",max(s["need"] for s in slots), [ (s["slot"],s["need"]) for s in slots if s["need"]>5.2])
print("still/card runtime",round(sum(s["need"] for s in slots if s["type"] in("PHOTO","CARD")),1))
