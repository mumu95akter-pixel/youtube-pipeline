import json, html, sys
sys.path.insert(0,"v4")
from picks import PICKS
slots=json.load(open("v4/slot_map.json")); rows={r["slot"]:r for r in json.load(open("v4/review/rows.json"))}
vo=json.load(open("public/data/vo_words.json"))
OV={"24":(1,"Identity unconfirmed: bald man in a Nightline clip. Awaiting your yes/no that it is Van Meter"),"57":(1,"Donda photo OK; no usable 2007 VMAs photo (only Getty/Alamy watermarked results)")}
UNRES={"24","57","37b","22","101","108"}
def sc(s):
    k=s["slot"]
    if k in PICKS: return PICKS[k][0] and PICKS[k][1], PICKS[k][2]
    if k in OV: return OV[k]
    return 2,""
def tc(t): return f"{int(t//60)}:{t%60:04.1f}"
H=[]; cnt={0:0,1:0,2:0}; absn=0; sec={}; rt={"PX":0,"ABS":0,"CLIP":0,"PHOTO":0,"CARD":0}
tab=[]
for s in slots:
    k=s["slot"]; score,why=sc(s); score=PICKS[k][1] if k in PICKS else score
    cnt[score]+=1; rt[s["type"]]+=s["need"]
    r=rows[k]; imgs="".join(f'<img src="v4/review/f/{f.split("/")[-1]}">' for f in r["frames"]) or f'<div class="ph">{html.escape(s["type"])}<br>{html.escape(s["see"][:60])}</div>'
    flag=" unres" if k in UNRES else ""
    tab.append(f'<tr class="s{score}{flag}"><td>{html.escape(k)}</td><td>{tc(s["start"])}-{tc(s["show_until"])}<br><small>{s["need"]}s</small></td><td class="n">{html.escape(s["text"])}</td><td><b>{s["type"]}</b><br>{html.escape(s["see"])}</td><td class="im">{imgs}</td><td><small>{html.escape(s["query"] or s["asset"])}<br>{html.escape(r["src"])}</small></td><td class="sc">{score}<small>{html.escape(why or s["note"])}</small></td></tr>')
    tab[-1]=tab[-1]
tot=sum(cnt.values()); T=slots[-1]["show_until"]
summ=f"""<h1>Slot vs narration review (V4)</h1>
<p><b>Status: WAITING FOR YOUR APPROVAL. Nothing rendered, nothing transcoded.</b> VO = public/audio/scene_01..07.wav joined with {vo['gap_between_scenes']}s gaps = {T:.1f}s; word times in public/data/vo_words.json (faster-whisper small.en, per scene).</p>
<ul><li>Slots: {tot} | score 2: {cnt[2]} ({cnt[2]*100//tot}%) | score 1: {cnt[1]} | score 0: {cnt[0]}</li>
<li>Abstract (labelled) runtime: {rt['ABS']:.1f}s = {rt['ABS']/T*100:.1f}% (cap 10%)</li>
<li>Runtime by type: Pexels {rt['PX']:.0f}s, abstract {rt['ABS']:.0f}s, clips {rt['CLIP']:.0f}s, photos {rt['PHOTO']:.0f}s, cards {rt['CARD']:.0f}s</li>
<li class="w">scene_01 audio starts at "Kanye West is out there recording music." The sentence "According to a new biography, here's what happened in Uganda in October 2018." is NOT in the scene_01.wav (checked by re-transcribing the first 8s). The V4 starter slot for it is skipped.</li>
<li>Rows in amber (<span class="u">unresolved</span>) need your decision or a missing asset. Red = score 0.</li></ul>"""
css="body{background:#111;color:#ddd;font:13px system-ui;margin:16px}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #333;padding:4px 6px;vertical-align:top}th{position:sticky;top:0;background:#222}.n{width:20%;font-size:14px}.im img{width:150px;margin-right:2px}.ph{width:150px;height:84px;background:#222;color:#888;display:flex;align-items:center;justify-content:center;text-align:center;font-size:11px}.sc{font-size:18px;text-align:center}.sc small{display:block;font-size:11px;color:#aaa;text-align:left}tr.s1 td.sc{color:#fc3}tr.s0 td{background:#3a1515}tr.unres td:first-child{background:#5a4210}.w{color:#fc3}small{color:#999}"
open("slot_review.html","w",encoding="utf-8").write(f"<!doctype html><meta charset=utf-8><title>slot review</title><style>{css}</style>{summ}<table><tr><th>slot</th><th>time (VO)</th><th>exact narration</th><th>type / must see</th><th>chosen asset frames (start/mid/end)</th><th>query / source</th><th>score</th></tr>{''.join(tab)}</table>")
md=["| slot | time | narration | type | see | query/asset | score | note |","|---|---|---|---|---|---|---|---|"]
for s in slots:
    score,why=sc(s); score=PICKS[s["slot"]][1] if s["slot"] in PICKS else score
    md.append(f'| {s["slot"]} | {tc(s["start"])}-{tc(s["show_until"])} | {s["text"]} | {s["type"]} | {s["see"]} | {s["query"] or s["asset"]} | {score} | {why or s["note"]} |')
open("v4/slot_map.md","w",encoding="utf-8").write("\n".join(md))
print(cnt, f"2s={cnt[2]*100/tot:.0f}%", {k:round(v) for k,v in rt.items()}, "total",round(T,1))
print("unresolved:",sorted(UNRES))
