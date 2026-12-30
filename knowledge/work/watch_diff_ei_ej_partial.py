#!/usr/bin/env python3
"""PARTIAL diff ei->ej: only the 5 stores that fetched cleanly.
NA (p6/p7 WAF-blocked) and Maggard (p1 WAF-blocked) are SKIPPED this run —
diffing partial pages would false-delist. Filenames written explicitly."""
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
diff("B&M", "barristerandmann_products_2026-11-24ei.json", "barristerandmann_products_2026-11-24ej.json")
diff("CL", "chatillonlux_products_2026-11-24ei.json", "chatillonlux_products_2026-11-24ej.json")
diff("BlackShip", "blackshipgroomingco_products_2026-11-24ei.json", "blackshipgroomingco_products_2026-11-24ej.json")
diff("BattleBros", "battlebrothers_products_2026-11-24ei.json", "battlebrothers_products_2026-11-24ej.json")
diff("HoM", "houseofmammoth_products_2026-11-24ei.json", "houseofmammoth_products_2026-11-24ej.json")
hom = load("houseofmammoth_products_2026-11-24ej.json")
print("HoM seaforth hits:", [p["handle"] for p in hom if "seaforth" in p["handle"].lower() or "seaforth" in (p.get("title") or "").lower()])
tusk = [v for p in hom if "tusk" in p["handle"].lower() for v in p["variants"]]
print("HoM Tusk variants:", len(tusk), "avail:", sum(1 for v in tusk if v.get("available")))
print("HoM Tusk Indigo variant:", [(v.get("title"), v.get("available"), v.get("price")) for p in hom if "tusk" in p["handle"].lower() for v in p["variants"] if "indigo" in (v.get("title") or "").lower()])
bm = load("barristerandmann_products_2026-11-24ej.json")
print("B&M deo/lip handles:", [p["handle"] for p in bm if "deodorant" in p["handle"] or "lip" in p["handle"]])
print("B&M bulk updated_at:", sorted(set(p.get("updated_at") or "" for p in bm))[-3:])
bb = load("battlebrothers_products_2026-11-24ej.json")
print("BattleBros Non US:", [(p["handle"], p["variants"][0].get("price"), p["variants"][0].get("available")) for p in bb if "non us" in (p.get("title") or "").lower()])
print("BattleSisters hits:", [p["handle"] for p in bb if "sister" in p["handle"].lower() or "sister" in (p.get("title") or "").lower()])
bs = load("blackshipgroomingco_products_2026-11-24ej.json")
print("BlackShip latest created:", max(p.get("created_at") or "" for p in bs))
print("BlackShip Final items:", [(p["handle"], any(v.get("available") for v in p["variants"])) for p in bs if "final" in p["handle"].lower()])
print("BlackShip Final-title items:", [(p["title"], any(v.get("available") for v in p["variants"])) for p in bs if "final" in (p.get("title") or "").lower()])
cl = load("chatillonlux_products_2026-11-24ej.json")
print("CL TBD titles:", [(p["title"], any(v.get("available") for v in p["variants"])) for p in cl if "discontinu" in (p.get("title") or "").lower()])
print("CL prices:", [(p["title"], p["variants"][0].get("price")) for p in cl if "confluence" in p["handle"] or "la-petite-prairie" in p["handle"]])
na5 = load("nakedarmor_products_2026-11-24ej_p[1-5].json")
print("NA p1-p5 only (p6/p7 WAF-blocked):", len(na5), "products, avail:", sum(1 for p in na5 if avail(p)))
