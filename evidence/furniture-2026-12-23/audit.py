"""Run with Python 3 from the chicago/4d directory of the code checkout."""
import gzip
import json
import struct
from collections import Counter
from pathlib import Path

catalog = Path("interiors/furniture")
models = json.loads((catalog / "models.json").read_bytes())["models"]
assets = {key: model["glb"] for key, model in models.items() if "glb" in model}
with gzip.open("renderers/web/architecture/rooms.json.gz") as index:
    plans = json.load(index)

print("Models, detailed, unique media paths, plans, rooms:", len(models), len(assets),
      len({g["media"] for g in assets.values()}), len(plans), sum(len(p["rooms"]) for p in plans.values()))
print("Sources:", Counter(g["source"].split(":")[0] for g in assets.values()))
print("Missing glb.size:", sorted(k for k, g in assets.items() if "size" not in g))
print("Year | museum | drawn | detailed | same-year IDs used | plans | rooms | no detailed | positioned rooms")
uses = Counter()
layouts = set()
for year in sorted({str(p["year"]) for p in plans.values()}):
    group = [p for p in plans.values() if str(p["year"]) == year]
    rooms = [room for p in group for room in p["rooms"]]
    pieces = Counter()
    for room in rooms:
        pieces.update(room["pieces"])
        if year in {"1893", "1933"}:
            layouts.add((year, room["kind"], tuple(sorted(room["pieces"].items()))))
    uses.update(pieces)
    era = {k: g for k, g in assets.items() if g["file"].startswith(year + "/")}
    drawn = sum(g["source"].startswith("reconstructed") for g in era.values())
    print(year, len(era) - drawn, drawn, len(era), len(era.keys() & pieces.keys()), len(group),
          len(rooms), sum(assets.keys().isdisjoint(r["pieces"]) for r in rooms),
          sum("positions" in r for r in rooms), sep=" | ")
    borrowed = (pieces.keys() & assets.keys()) - era.keys()
    if borrowed:
        print("  Other years:", sorted(borrowed))
print("Distinct 1893/1933 year, room kind and inventory tuples:", len(layouts))
print("Detailed IDs referenced:", len(assets.keys() & uses.keys()))
print("Most frequent:", Counter({k: uses[k] for k in assets}).most_common(5))
print("MiB total, largest (bytes, ID):", round(sum(g["bytes"] for g in assets.values()) / 2**20, 2),
      max((g["bytes"], k) for k, g in assets.items()))
for plan, index in [("state_new_jersey_1893", 0), ("house_of_tomorrow_1933", 3)]:
    room = plans[plan]["rooms"][index]
    print(plan, index, "distinct detailed bytes:", sum(assets[k]["bytes"] for k in room["pieces"] if k in assets))

slots = Counter()
for asset in assets.values():
    with (catalog / "generated" / asset["file"]).open("rb") as stream:
        stream.seek(12)
        length, kind = struct.unpack("<I4s", stream.read(8))
        assert kind == b"JSON"
        doc = json.loads(stream.read(length))
    for material in doc.get("materials", []):
        slots.update(k for k in material if k.endswith("Texture"))
        slots.update(k for k in material.get("pbrMetallicRoughness", {}) if k.endswith("Texture"))
print("Material texture slots:", slots)
