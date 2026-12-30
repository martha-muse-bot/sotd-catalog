#!/usr/bin/env python3
"""Diff watch suffixes dk->dl. NOTE: arguments must name TWO DIFFERENT
suffixes — a sed replacing the old suffix in both args produces a
self-diff that reports zero flips vacuously (256 run method note)."""
import json, glob
D = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots"
def load(pat):
    out = []
    for f in sorted(glob.glob(f"{D}/{pat}")):
        out += json.load(open(f))["products"]
    return out
def avail(p): return any(v.get("available") for v in p.get("variants", []))
def diff(store, po, pn):
    assert po != pn, "self-diff!"
    o = {p["handle"]: p for p in load(po)}
    n = {p["handle"]: p for p in load(pn)}
    flips = []
    for h in sorted(set(o) | set(n)):
        if h not in o: flips.append((h, "NEW", avail(n[h])))
        elif h not in n: flips.append((h, "DELISTED", avail(o[h])))
        elif avail(o[h]) != avail(n[h]): flips.append((h, "AVAIL %s->%s" % (avail(o[h]), avail(n[h])), avail(n[h])))
    print(f"{store}: {len(o)} -> {len(n)} products, avail {sum(avail(p) for p in o.values())} -> {sum(avail(p) for p in n.values())}")
    for f in flips: print("   FLIP:", f)
diff("B&M", "barristerandmann_products_2026-11-22dk.json", "barristerandmann_products_2026-11-22dl.json")
diff("CL", "chatillonlux_products_2026-11-22dk.json", "chatillonlux_products_2026-11-22dl.json")
diff("BlackShip", "blackshipgroomingco_products_2026-11-22dk.json", "blackshipgroomingco_products_2026-11-22dl.json")
diff("BattleBros", "battlebrothers_products_2026-11-22dk.json", "battlebrothers_products_2026-11-22dl.json")
diff("HoM", "houseofmammoth_products_2026-11-22dk.json", "houseofmammoth_products_2026-11-22dl.json")
diff("NA", "nakedarmor_products_2026-11-22dk_p*.json", "nakedarmor_products_2026-11-22dl_p*.json")
diff("Maggard", "maggardrazors_products_2026-11-22dk_p*.json", "maggardrazors_products_2026-11-22dl_p*.json")
hom = load("houseofmammoth_products_2026-11-22dl.json")
print("HoM seaforth hits:", [p["handle"] for p in hom if "seaforth" in p["handle"].lower() or "seaforth" in (p.get("title") or "").lower()])
