import json
def load(f):
    d = json.load(open(f))
    return d["products"] if isinstance(d, dict) and "products" in d else d
def avail(p): return any(v.get("available") for v in p.get("variants", []))
def allavail(p): return all(v.get("available") for v in p.get("variants", []))
def diff(store, old, new):
    o = {p["handle"]: p for p in load(old)}
    n = {p["handle"]: p for p in load(new)}
    print(f"{store}: {len(o)} -> {len(n)} products, any-avail {sum(avail(p) for p in o.values())} -> {sum(avail(p) for p in n.values())}, all-avail {sum(allavail(p) for p in o.values())} -> {sum(allavail(p) for p in n.values())}")
    for h in sorted(set(o) | set(n)):
        if h not in o: print("   FLIP:", h, "NEW", avail(n[h]))
        elif h not in n: print("   FLIP:", h, "DELISTED", avail(o[h]))
        elif avail(o[h]) != avail(n[h]): print("   FLIP:", h, f"AVAIL {avail(o[h])}->{avail(n[h])}")
    return o, n
bm_o, bm_n = diff("B&M", "barristerandmann_products_2026-12-15_03.json", "barristerandmann_products_2026-12-15_05.json")
st_o, st_n = diff("Stirling", "stirlingsoap_products_2026-12-15_03.json", "stirlingsoap_products_2026-12-15_05.json")
cl_o, cl_n = diff("CL", "chatillonlux_products_2026-12-15_03.json", "chatillonlux_products_2026-12-15_05.json")
ub = bm_n.get("ubrique-aftershave-splash")
print("Ubrique splash:", ub["variants"][0]["available"] if ub else "MISSING", ub["variants"][0].get("price") if ub else "")
soaps = [p for p in bm_n.values() if "shaving-soap" in p["handle"]]
print("B&M shaving-soap listings:", len(soaps), "available:", sum(avail(p) for p in soaps), [p["handle"] for p in soaps if avail(p)])
print("B&M newest created:", max(p["created_at"] for p in bm_n.values()))
print("B&M bulk updated_at:", sorted({p["updated_at"] for p in bm_n.values()})[-3:])
for h in ["goron-spice-bath-soap","goron-spice-eau-de-toilette","goron-spice-shaving-soap","goron-spice-aftershave-splash","goron-spice-post-shave-balm"]:
    p = st_n.get(h)
    print("Stirling", h, "->", avail(p) if p else "MISSING", [v.get("price") for v in p["variants"]] if p else "")
print("Stirling any-avail total:", sum(avail(p) for p in st_n.values()))
for p in cl_n.values():
    if "To Be Discontinued" in p.get("title",""):
        print("CL TBD:", p["title"], [v.get("available") for v in p["variants"]], [v.get("price") for v in p["variants"]])
# variant-level check for any any-avail flip, to catch spurious flips
for store,(o,n) in {"B&M":(bm_o,bm_n),"Stirling":(st_o,st_n),"CL":(cl_o,cl_n)}.items():
    for h in sorted(set(o)&set(n)):
        if avail(o[h])!=avail(n[h]):
            print(store,"variant detail",h,"old",[v.get("available") for v in o[h]["variants"]],"new",[v.get("available") for v in n[h]["variants"]])
