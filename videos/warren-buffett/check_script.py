"""Diff each VO chunk transcript against its script section (scripts/wb.md narration only)."""
import json, re, difflib
txt = open("scripts/wb.md", encoding="utf-8").read()
nar = txt.split("## The script", 1)[1].split("## CTR package", 1)[0]
secs = re.split(r"^### .*$", nar, flags=re.M)[1:]
names = re.findall(r"^### .*?(\w+)\s*$", nar, flags=re.M)
def norm(s):
    s = re.sub(r"\[On screen:.*?\]", " ", s, flags=re.S).lower()
    s = s.replace("—", " ").replace("percent", "%").replace("$", "")
    s = re.sub(r"(\d)\s*,\s*(\d)", r"\1\2", s); s = re.sub(r"(\d)\s+\.(\d)", r"\1.\2", s)
    s = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", s); s = s.replace("favourite", "favorite")
    s = re.sub(r"\s+%", "%", s)
    return [t.strip(".") for t in re.findall(r"[a-z0-9%.']+", s) if t.strip(".")]
for i, (nm, sec) in enumerate(zip(names, secs), 1):
    w = json.load(open(f"out/warren-buffett/asr_{i}.json"))
    a, b = norm(sec), norm(" ".join(x[0] for x in w))
    print(f"== Chunk{i} vs {nm}: script {len(a)} words, VO {len(b)} words")
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal": print(f"  {op:7} script: {' '.join(a[max(0,i1-3):i2+3])!r}\n          VO:     {' '.join(b[max(0,j1-3):j2+3])!r}")
