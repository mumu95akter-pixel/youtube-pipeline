import json, os
P = "out/stewart/scenes.json"
d = json.load(open(P, encoding="utf-8"))
rej = {12: ["img-03"], 11: ["img-04"], 10: ["img-02"], 9: ["img-05"], 3: ["img-01"]}
for s in d["scenes"]:
    for im in list(s.get("image_files", [])):
        if any(os.path.basename(im["file"]).startswith(r) for r in rej.get(s["index"], [])):
            p = os.path.join("public", im["file"])
            if os.path.exists(p): os.remove(p)
            s["image_files"].remove(im); print("rejected", im["file"])
Q = {
 3: ["Mirfield Yorkshire town centre", "Mirfield Calderdale mill chimney", "Mirfield railway station Yorkshire", "Patrick Stewart Huddersfield Mirfield"],
 4: ["Patrick Stewart Royal Shakespeare Company Hamlet 1970s", "Patrick Stewart young actor 1970s theatre", "Patrick Stewart Shakespeare stage performance"],
 8: ["Patrick Stewart Claudius Hamlet David Tennant RSC", "Patrick Stewart Macbeth Chichester 2007", "Sir Patrick Stewart knighthood Buckingham Palace 2010", "Patrick Stewart Antony Cleopatra Harriet Walter"],
 9: ["Ian McKellen Patrick Stewart bowler hats Times Square", "Statue of Liberty Patrick Stewart Ian McKellen bowler hats", "Patrick Stewart Ian McKellen Coney Island", "Patrick Stewart Ian McKellen New York Waiting for Godot promo"],
 10: ["Avengers Doomsday teaser poster Professor X", "Patrick Stewart reading Shakespeare sonnet lockdown"],
}
for s in d["scenes"]:
    if s["index"] in Q: s["image_queries"] = Q[s["index"]]
json.dump(d, open(P, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
