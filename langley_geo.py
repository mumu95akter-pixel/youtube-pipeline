"""Project simplified world + US-state outlines (public domain Natural Earth derived GeoJSON)
into SVG path strings for the Langley video's maps -> src/langley/geo.json"""
import json, math

def rings(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    return [p[0] for p in geom["coordinates"]]

def path(rs, proj, step=1):
    out = []
    for r in rs:
        pts = [proj(lon, lat) for lon, lat in r[::step]]
        out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z")
    return "".join(out)

# --- US: equirectangular with latitude correction ---
K = math.cos(math.radians(37))
def us(lon, lat):
    return ((lon + 125) * K * 16, (50 - lat) * 16)
W_US, H_US = round((125 - 66) * K * 16), round((50 - 24) * 16)
states = json.load(open("out/geo/states.json", encoding="utf-8"))["features"]
us_paths = {}
for f in states:
    n = f["properties"]["name"]
    if n in ("Alaska", "Hawaii", "Puerto Rico"):
        continue
    us_paths[n] = path(rings(f["geometry"]), us)

# --- World: equirectangular, 2 deg precision ---
def wd(lon, lat):
    return ((lon + 180) * 2.8, (90 - lat) * 2.8)
world = json.load(open("out/geo/world.json", encoding="utf-8"))["features"]
w_paths = {}
for f in world:
    if f["properties"]["name"] == "Antarctica":
        continue
    w_paths[f["id"]] = path(rings(f["geometry"]), wd, step=2)

pins = {
    "Nashville": us(-86.78, 36.16), "Austin": us(-97.74, 30.27),
    "UK": wd(-1.5, 52.8), "Canada": wd(-98, 57), "Australia": wd(134, -25), "Netherlands": wd(5.3, 52.2),
}
json.dump(dict(us=dict(w=W_US, h=H_US, states=us_paths), world=dict(w=360 * 2.8, h=180 * 2.8, countries=w_paths), pins=pins),
          open("src/langley/geo.json", "w"), separators=(",", ":"))
print(W_US, H_US, len(us_paths), len(w_paths), pins)
