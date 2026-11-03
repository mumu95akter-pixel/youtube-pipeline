"""Natural Earth world (public domain) -> src/trump/geo.json: equirectangular box lon -100..135, lat -18..66, pins for NY / London / Riyadh / Singapore."""
import json, math
world = json.load(open("out/geo/world.json", encoding="utf-8"))["features"]
lon0, lon1, lat0, lat1 = -100, 135, -18, 66; W = 2200; k = math.cos(math.radians(30)); H = round(W * (lat1 - lat0) / ((lon1 - lon0) * k))
def P(lon, lat): return [round((lon - lon0) / (lon1 - lon0) * W, 1), round((lat1 - lat) / (lat1 - lat0) * H, 1)]
def rings(g): return [g["coordinates"][0]] if g["type"] == "Polygon" else [p[0] for p in g["coordinates"]]
paths = []
for f in world:
    if f["properties"].get("name") == "Antarctica": continue
    for r in rings(f["geometry"]):
        if not any(lon0 - 5 <= x <= lon1 + 5 and lat0 - 5 <= y <= lat1 + 5 for x, y in r): continue
        pts = r[::2] if len(r) > 60 else r
        paths.append("M" + "L".join(f"{a},{b}" for a, b in (P(x, y) for x, y in pts)) + "Z")
pins = {"New York": P(-74.0, 40.7), "London": P(-0.13, 51.5), "Riyadh": P(46.7, 24.7), "Singapore": P(103.8, 1.35)}
json.dump({"w": W, "h": H, "d": "".join(paths), "pins": pins}, open("src/trump/geo.json", "w"), separators=(",", ":"))
print(W, H, len(paths), pins)
