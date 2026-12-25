#!/usr/bin/env python3
"""T-4578: give the drawn bedstead, the cot and the crib their mattress companions.

Run from chicago/4d after wire_generated.py has wired the picks:
    python3 mattress.py interiors/furniture/models.json
"""
import json
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "interiors/furniture/models.json"
doc = json.load(open(path, encoding="utf-8"))
M = doc["models"]


def mat(base, shrink, rail_h, mattress, extra=None):
    b = M[base]
    w, h, length = b["glb"]["size"]
    mid = base + "_mattress"
    M[mid] = {
        "family": "bed",
        "size": [round(w - shrink[0], 3), h, round(length - shrink[1], 3)],
        "params": {"style": "mattress", "rail_h": rail_h, "mattress": mattress, **(extra or {})},
        "materials": {"cloth": b["materials"]["cloth"]},
        "reference": b["reference"],
    }
    b["glb"]["with"] = mid


mat("bed_high_headboard_gbedstead_drawn", (0.2, 0.16), 0.44, 0.2)
mat("cot_gcot_met442", (0.13, 0.16), 0.46, 0.08, {"pillow": False})
mat("crib_gcrib_met20534", (0.12, 0.18), 0.55, 0.06)
open(path, "w", encoding="utf-8").write(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
