"""Hard-link only the files renders/supermodels-90s.json uses (+ fonts-free fx/grid/bg) into out/supermodels-90s/pub (no copy, same volume),
so the Remotion bundler copies ~this video's media instead of the whole shared public/ (3 GB)."""
import json, os, shutil
P = "out/supermodels-90s/pub"; R = json.load(open("renders/supermodels-90s.json", encoding="utf-8"))
need = {R["audio"]}
for s in R["slots"]:
    for k in ("file", "then", "now", "photo", "tile"):
        if isinstance(s.get(k), str): need.add(s[k])
    need.update(s.get("files") or [])
for x in list(need):
    if x.startswith("images/sm90/") and "/grid/" not in x and "/fx/" not in x: need.add(x.replace("images/sm90/", "images/sm90/bg/"))
need.update(f"images/sm90/fx/grain_{i}.png" for i in range(4))
shutil.rmtree(P, ignore_errors=True); n = 0
for x in sorted(need):
    src = f"public/{x}"; dst = f"{P}/{x}"; os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(src): print("MISSING", src); continue
    os.link(src, dst); n += os.path.getsize(src)
print(len(need), "files", n // 2**20, "MB")
