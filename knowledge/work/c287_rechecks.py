import json, glob
D = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots"
def load(store, date_suf, pages=None):
    out = []
    if pages is None:
        out = json.load(open(f"{D}/{store}_products_{date_suf}.json"))["products"]
    else:
        for p in pages:
            out += json.load(open(f"{D}/{store}_products_{date_suf}_p{p}.json"))["products"]
    return {p["handle"]: p for p in out}
def avail(p):
    return any(v.get("available") for v in p.get("variants", []))
bm = load("barristerandmann", "2026-11-21cs")
mg = load("maggardrazors", "2026-11-21cs", range(1,15))
# (220) FG + LGC Hand & Body
for h in ("hand-body-soap-fougere-gothique", "hand-body-soap-le-grand-chypre"):
    p = bm.get(h)
    print("(220)", h, "ABSENT" if p is None else ("avail" if avail(p) else "SOLD OUT"))
# (235) Lavanille
for h in ("lavanille-aftershave-balm", "lavanille-eau-de-toilette", "hand-body-soap-lavanille",
          "lavanille-tallow-shaving-soap-essential-oil-fragrance-oil", "lavanille-aftershave"):
    p = bm.get(h)
    print("(235)", h, "ABSENT" if p is None else ("avail" if avail(p) else "SOLD OUT"))
# Lavanille sample?
print("(235) lavanille handles:", sorted(h for h in bm if "lavanille" in h))
# (239) FG splash + FMM HB
for h in ("fougere-gothique-aftershave-splash", "hand-body-soap-the-full-measure-of-man"):
    p = bm.get(h)
    print("(239)", h, "ABSENT" if p is None else ("avail" if avail(p) else "SOLD OUT"))
# (259) LAV HB True count across all B&M snapshots
true_n = 0; total = 0
for f in sorted(glob.glob(f"{D}/barristerandmann_products_*.json")):
    d = json.load(open(f))
    ps = {p["handle"]: p for p in d["products"]}
    p = ps.get("hand-body-soap-lavanille")
    total += 1
    if p is not None and avail(p):
        true_n += 1
print("(259) LAV Hand & Body True in", true_n, "of", total, "B&M snapshots")
# (274) Merkur 46C in Maggard cs
hits = [h for h in mg if "46c" in h.lower() or "46-c" in h.lower()]
print("(274) 46c handles in Maggard cs:", hits)
# (152) deodorant / lip balm handles in B&M cs
print("(152) deo/lip handles:", [h for h in bm if "deodor" in h or "lip-balm" in h or "lipbalm" in h])
