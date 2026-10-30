import json, re
T = {1:"Cold open",2:"What happened",3:"Mirfield",4:"The stage years",5:"Almost not Picard",6:"Make it so",7:"Professor X",8:"Sir Patrick",9:"Patrick and Ian",10:"The last act",11:"The tributes",12:"Engage"}
Q = {
 1:["Patrick Stewart portrait Captain Picard","Patrick Stewart Professor X Charles Xavier"],
 2:["Patrick Stewart portrait 2023","Patrick Stewart with wife Sunny Ozell red carpet"],
 3:["Mirfield West Yorkshire town","Mirfield Yorkshire old street 1950s","Mirfield mill town historic photograph","Patrick Stewart childhood Mirfield"],
 4:["Bristol Old Vic Theatre School building","Patrick Stewart Royal Shakespeare Company 1970s production","Patrick Stewart young Shakespeare stage","Royal Shakespeare Theatre Stratford-upon-Avon"],
 5:["UCLA Royce Hall","Robert Justman Star Trek producer","Star Trek The Next Generation cast 1987","Gene Roddenberry portrait","Patrick Stewart Ian McKellen young"],
 6:["Captain Picard Star Trek The Next Generation Make it so","Star Trek First Contact Picard","Patrick Stewart Picard facepalm","Star Trek Next Generation bridge crew Enterprise-D"],
 7:["Patrick Stewart Hugh Jackman Logan Berlin Film Festival 2017","Professor X X-Men Patrick Stewart","Seth MacFarlane American Dad Stan Smith Bullock","Patrick Stewart Hugh Jackman premiere"],
 8:["Patrick Stewart Antony and Cleopatra Olivier","Patrick Stewart Claudius Hamlet David Tennant","Patrick Stewart Macbeth 2008","Patrick Stewart knighted 2010 Buckingham Palace","Patrick Stewart Olivier Award"],
 9:["Patrick Stewart Ian McKellen bowler hats New York","Patrick Stewart Ian McKellen Times Square bowler hat","Patrick Stewart Ian McKellen Statue of Liberty bowler hats","Patrick Stewart Ian McKellen Coney Island","Patrick Stewart Sunny Ozell wedding 2013","Waiting for Godot Broadway Patrick Stewart Ian McKellen"],
 10:["Making It So Patrick Stewart memoir book cover","Avengers Doomsday poster","Star Trek Picard season 3 cast","Patrick Stewart The Sheep Detectives"],
 11:["Ian McKellen Patrick Stewart portrait","Jonathan Frakes Patrick Stewart","William Shatner portrait","Hugh Jackman Patrick Stewart"],
 12:["Patrick Stewart portrait smile","Patrick Stewart Sunny Ozell","Patrick Stewart Captain Picard Engage"],
}
sc = []
for i in range(1,13):
    txt = open("scripts/patrick-stewart-script-v2.txt",encoding="utf-8").read()
    m = re.search(r"=== scene_%02d\.wav.*?===\n(.*?)(?=\n=== scene_|\Z)" % i, txt, re.S)
    sc.append(dict(index=i,title=T[i],chapter=None,narration=m.group(1).strip() if m else "",image_queries=Q[i],keywords=[],clips=[],stock_queries=[]))
json.dump(dict(scenes=sc),open("out/stewart/scenes.json","w"),indent=1)
