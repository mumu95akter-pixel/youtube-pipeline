"""World GeoJSON -> SVG paths for the Stewart tribute maps (UK pin on Mirfield, UK -> LA arc).
Writes src/stewart/geo.json: { uk: {w,h,paths,pins}, arc: {w,h,paths,pins} }"""
import json, math

world = json.load(open("out/geo/world.json", encoding="utf-8"))["features"]


def rings(g):
    return [g["coordinates"][0]] if g["type"] == "Polygon" else [p[0] for p in g["coordinates"]]


def build(box, width, ids, pins, step=1):
    lon0, lon1, lat0, lat1 = box
    k = math.cos(math.radians((lat0 + lat1) / 2))
    w = width
    h = round(w * (lat1 - lat0) / ((lon1 - lon0) * k))

    def proj(lon, lat):
        return [round((lon - lon0) / (lon1 - lon0) * w, 1), round((lat1 - lat) / (lat1 - lat0) * h, 1)]

    paths = {}
    for f in world:
        if f["id"] not in ids:
            continue
        d = ""
        for r in rings(f["geometry"]):
            if not any(lon0 - 2 <= x <= lon1 + 2 and lat0 - 2 <= y <= lat1 + 2 for x, y in r):
                continue
            pts = r[::step] if len(r) > 40 else r
            d += "M" + "L".join(f"{p[0]},{p[1]}" for p in (proj(x, y) for x, y in pts)) + "Z"
        if d:
            paths[f["id"]] = d
    return {"w": w, "h": h, "paths": paths, "pins": {n: proj(lon, lat) for n, (lon, lat) in pins.items()}}


out = {
    "uk": build((-11, 3, 49.5, 61), 900, {"GBR", "IRL", "FRA", "NLD", "BEL", "NOR"},
                {"Mirfield": (-1.69, 53.67)}, 1),
    "arc": build((-128, 12, 24, 62), 1700, {"USA", "CAN", "GBR", "IRL", "FRA", "ESP", "PRT", "MEX", "DEU", "NLD", "BEL", "NOR", "SWE", "DNK"},
                 {"Mirfield": (-1.69, 53.67), "Los Angeles": (-118.24, 34.05)}, 2),
}
json.dump(out, open("src/stewart/geo.json", "w"), separators=(",", ":"))
print({k: (v["w"], v["h"], list(v["paths"]), v["pins"]) for k, v in out.items()})
