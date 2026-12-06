"""Print a clip transcript with times (or the context around a phrase). Usage: findline.py <id> [phrase] [ctx words]"""
import json, re, sys
w = json.load(open(f"out/warren-buffett/clipasr/{sys.argv[1]}.json", encoding="utf-8"))
n = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
if len(sys.argv) > 2:
    p = [n(x) for x in sys.argv[2].split()]; c = int(sys.argv[3]) if len(sys.argv) > 3 else 25
    for i in range(len(w)):
        if [n(x[0]) for x in w[i:i+len(p)]] == p:
            a = max(0, i - c); print(f"@{w[i][1]:.2f}: " + " ".join(f"{x[0]}" if k % 8 else f"[{x[1]:.1f}]{x[0]}" for k, x in enumerate(w[a:i+len(p)+c], a)))
else:
    line = []; t0 = None
    for x in w:
        if t0 is None: t0 = x[1]
        line.append(x[0])
        if re.search(r"[.?!]$", x[0]) or len(line) > 30: print(f"[{t0:7.2f}-{x[2]:7.2f}] {' '.join(line)}"); line = []; t0 = None
    if line: print(f"[{t0:7.2f}] {' '.join(line)}")
