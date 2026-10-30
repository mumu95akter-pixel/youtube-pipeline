import json, os
P="out/stewart/scenes.json"; d=json.load(open(P,encoding="utf-8"))
rej={3:[2,3,4,5,9,12],4:[2,4,6,8,12,13],8:[5,6,8,9],9:[5,6,8,9,10,11,12],10:[5,7,11]}
for s in d["scenes"]:
    for im in list(s.get("image_files",[])):
        n=int(os.path.basename(im["file"]).split("-")[1].split(".")[0])
        if n in rej.get(s["index"],[]):
            p=os.path.join("public",im["file"])
            if os.path.exists(p): os.remove(p)
            s["image_files"].remove(im)
json.dump(d,open(P,"w",encoding="utf-8"),indent=1,ensure_ascii=False)
for s in d["scenes"]: print(s["index"],[os.path.basename(i["file"]) for i in s.get("image_files",[])])
