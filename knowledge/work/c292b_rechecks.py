import json, glob
D = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots"
def load(pat):
    out = []
    for f in sorted(glob.glob(f"{D}/{pat}")):
        out += json.load(open(f))["products"]
    return {p["handle"]: p for p in out}
def avail(p):
    return any(v.get("available") for v in p.get("variants", []))

bm = load("barristerandmann_products_2026-11-21cu.json")
for h in ["hand-body-soap-fougere-gothique","hand-body-soap-le-grand-chypre",
          "hand-body-soap-the-full-measure-of-man","fougere-gothique-aftershave-splash",
          "lavanille-aftershave-balm","lavanille-eau-de-toilette-50-ml",
          "lavanille-tallow-shaving-soap-essential-oil-fragrance-oil","lavanille-aftershave"]:
    p = bm.get(h)
    print(h, "->", "ABSENT" if p is None else ("avail" if avail(p) else "SOLD OUT"))

# (259) LAV Hand & Body True count across ALL B&M snapshots
n_true = 0; n_snap = 0
for f in sorted(glob.glob(f"{D}/barristerandmann_products_*.json")):
    n_snap += 1
    prods = json.load(open(f))["products"]
    for p in prods:
        if p["handle"] == "lavanille-hand-body-soap" and avail(p):
            n_true += 1
print(f"LAV HB True count in all B&M snapshots (259): {n_true} of {n_snap}")
print("deo/lip handles in B&M cu (152):",
      [h for h in bm if "deodorant" in h or "lip-balm" in h or "lip balm" in h])
mg = load("maggardrazors_products_2026-11-21cu_p*.json")
print("46c handles in Maggard cu (274):", [h for h in mg if "46c" in h.lower()])
hm = load("houseofmammoth_products_2026-11-21cu.json")
print("seaforth hits in HoM cu (181):", [h for h in hm if "seaforth" in h.lower()])
# cheshire soap flip check (last run's flip)
print("cheshire soap (flip watch):", "avail" if avail(bm["cheshire-shaving-soap"]) else "False")
