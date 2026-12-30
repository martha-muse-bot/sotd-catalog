#!/usr/bin/env python3
"""Diff watch suffixes dt->du. Old and new filenames written explicitly;
never derive one from the other by replacement (self-diff trap)."""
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
diff("B&M", "barristerandmann_products_2026-11-23dt.json", "barristerandmann_products_2026-11-23du.json")
diff("CL", "chatillonlux_products_2026-11-23dt.json", "chatillonlux_products_2026-11-23du.json")
diff("BlackShip", "blackshipgroomingco_products_2026-11-23dt.json", "blackshipgroomingco_products_2026-11-23du.json")
diff("BattleBros", "battlebrothers_products_2026-11-23dt.json", "battlebrothers_products_2026-11-23du.json")
diff("HoM", "houseofmammoth_products_2026-11-23dt.json", "houseofmammoth_products_2026-11-23du.json")
diff("NA", "nakedarmor_products_2026-11-23dt_p*.json", "nakedarmor_products_2026-11-23du_p*.json")
diff("Maggard", "maggardrazors_products_2026-11-23dt_p*.json", "maggardrazors_products_2026-11-23du_p*.json")
hom = load("houseofmammoth_products_2026-11-23du.json")
print("HoM seaforth hits:", [p["handle"] for p in hom if "seaforth" in p["handle"].lower() or "seaforth" in (p.get("title") or "").lower()])
tusk = [v for p in hom if "tusk" in p["handle"].lower() for v in p["variants"]]
print("HoM Tusk variants:", len(tusk), "avail:", sum(1 for v in tusk if v.get("available")))
bm = load("barristerandmann_products_2026-11-23du.json")
print("B&M deo/lip handles:", [p["handle"] for p in bm if "deodorant" in p["handle"] or "lip" in p["handle"]])
bb = load("battlebrothers_products_2026-11-23du.json")
print("BattleBros Non US:", [(p["handle"], p["variants"][0].get("price"), p["variants"][0].get("available")) for p in bb if "non us" in (p.get("title") or "").lower() or ("non" in p["handle"].lower() and "us" in p["handle"].lower())])
# NOTE 2026-11-23 ~17:06: the old handle-only filter MISSED the pack — its handle is
# 'double-edge-razor-blades' (no 'non'/'us' in it); title match added. Verified live
# in du: 'Double Edge Razor Blades - Non US', $16.20, available:true.
print("BattleSisters hits:", [p["handle"] for p in bb if "sister" in p["handle"].lower() or "sister" in (p.get("title") or "").lower()])
bs = load("blackshipgroomingco_products_2026-11-23du.json")
print("BlackShip latest created:", max(p.get("created_at") or "" for p in bs))
