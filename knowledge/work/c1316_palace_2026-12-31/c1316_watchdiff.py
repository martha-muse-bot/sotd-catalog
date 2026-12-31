#!/usr/bin/env python3
"""Run 2026-12-30 ~23:06 — diff watch feeds vs 19:06 (c1308) baselines."""
import json

def load(p):
    try:
        return json.load(open(p))["products"]
    except Exception as e:
        print("ERR", p, e); return []

NEW = "/home/hatch/workspace/sotd/knowledge/work/c1316_palace_2026-12-31/watches/"
BASE = "/home/hatch/workspace/sotd/knowledge/work/c1312_jackie_miya_2026-12-30/watches/"
B1308 = "/home/hatch/workspace/sotd/knowledge/work/c1312_jackie_miya_2026-12-30/watches/"

def summ(ps):
    return {p["handle"]: (p["title"],
                         sum(1 for v in p["variants"] if v["available"]),
                         len(p["variants"]),
                         sorted(set(v["price"] for v in p["variants"])),
                         p.get("updated_at")) for p in ps}

for name, newfiles, basefiles in [
    ("B&M", ["bm_products.json"], [BASE + "bm_products.json"]),
    ("CL", ["cl_products.json"], [BASE + "cl_products.json"]),
    ("WWBW", ["wwbw_products.json"], [BASE + "wwbw_products.json"]),
    ("Stirling", [f"st_p{i}.json" for i in (1, 2, 3, 4)], [BASE + f"st_p{i}.json" for i in (1, 2, 3, 4)]),
    ("Urkunet", ["urkunet_products.json"], [B1308 + "urkunet_products.json"]),
    ("Arno", ["arno_products.json"], [B1308 + "arno_products.json"]),
]:
    cur = []
    for f in newfiles: cur += load(NEW + f)
    old = []
    for f in basefiles: old += load(f)
    cs, os_ = summ(cur), summ(old)
    print(f"== {name}: {len(old)} -> {len(cur)} products")
    added = sorted(set(cs) - set(os_)); removed = sorted(set(os_) - set(cs))
    changed = [h for h in set(cs) & set(os_) if cs[h][:4] != os_[h][:4]]
    print("  added:", added[:10])
    print("  removed:", removed[:10])
    for h in sorted(changed)[:30]:
        print("  CHANGED:", h, "| old:", os_[h][:4], "| new:", cs[h][:4])
    uts = set(v[4] for v in cs.values())
    print("  distinct updated_at:", len(uts), sorted(uts)[:2])
