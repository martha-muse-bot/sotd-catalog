#!/usr/bin/env python3
"""Diff watch suffixes di->dj; Maggard diffed di->dj (df was p1-only after the 403 wall)."""
import json, glob
D = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots"
def load(pat):
    out = []
    for f in sorted(glob.glob(f"{D}/{pat}")):
        out += json.load(open(f))["products"]
    return out
def avail(p): return any(v.get("available") for v in p.get("variants", []))
def diff(store, po, pn):
    o = {p["handle"]: p for p in load(po)}
    n = {p["handle"]: p for p in load(pn)}
    flips = []
    for h in sorted(set(o) | set(n)):
        if h not in o: flips.append((h, "NEW", avail(n[h])))
        elif h not in n: flips.append((h, "DELISTED", avail(o[h])))
        elif avail(o[h]) != avail(n[h]): flips.append((h, "AVAIL %s->%s" % (avail(o[h]), avail(n[h])), avail(n[h])))
    print(f"{store}: {len(o)} -> {len(n)} products, avail {sum(avail(p) for p in o.values())} -> {sum(avail(p) for p in n.values())}")
    for f in flips: print("   FLIP:", f)
diff("B&M", "barristerandmann_products_2026-11-22dj.json", "barristerandmann_products_2026-11-22dj.json")
diff("CL", "chatillonlux_products_2026-11-22dj.json", "chatillonlux_products_2026-11-22dj.json")
diff("BlackShip", "blackshipgroomingco_products_2026-11-22dj.json", "blackshipgroomingco_products_2026-11-22dj.json")
diff("BattleBros", "battlebrothers_products_2026-11-22dj.json", "battlebrothers_products_2026-11-22dj.json")
diff("HoM", "houseofmammoth_products_2026-11-22dj.json", "houseofmammoth_products_2026-11-22dj.json")
diff("NA", "nakedarmor_products_2026-11-22di_p*.json", "nakedarmor_products_2026-11-22di_p*.json")
print("Maggard: diffed di->dj")
diff("Maggard", "maggardrazors_products_2026-11-22di_p*.json", "maggardrazors_products_2026-11-22di_p*.json")
hom = load("houseofmammoth_products_2026-11-22dj.json")
print("HoM seaforth hits:", [p["handle"] for p in hom if "seaforth" in p["handle"].lower() or "seaforth" in (p.get("title") or "").lower()])
