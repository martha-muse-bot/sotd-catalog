#!/usr/bin/env python3
"""PARTIAL c301 rechecks, suffix ej: only stores that fetched cleanly.
Maggard (WAF-blocked) and NA (p6/p7 WAF-blocked) are SKIPPED this run."""
import json, glob
D = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots"
def load(store, date="2026-11-24", suf="ej", pages=None):
    out = []
    if pages is None:
        out = json.load(open(f"{D}/{store}_products_{date}{suf}.json"))["products"]
    else:
        for p in pages:
            out.extend(json.load(open(f"{D}/{store}_products_{date}{suf}_p{p}.json"))["products"])
    return out
def avail(p):
    return any(v.get("available") for v in p.get("variants", []))
bm = load("barristerandmann")
byh = {p["handle"]: p for p in bm}
for h in ["hand-body-soap-fougere-gothique", "hand-body-soap-le-grand-chypre",
          "fougere-gothique-aftershave-splash", "lavanille-tallow-shaving-soap-essential-oil-fragrance-oil",
          "lavanille-aftershave", "lavanille-eau-de-toilette-50-ml", "hand-body-soap-lavanille"]:
    p = byh.get(h)
    print(f"B&M {h}: {'ABSENT' if p is None else ('avail' if avail(p) else 'SOLD OUT')}")
print("B&M total:", len(bm), "avail:", sum(1 for p in bm if avail(p)))
print("B&M deo/lip handles:", [p["handle"] for p in bm if "deodorant" in p["handle"] or "lip-balm" in p["handle"]])
print("B&M FMM handles:", [p["handle"] for p in bm if "fougere-mysterieuse" in p["handle"] or "mysterieuse" in p["handle"]])
print("B&M lavanille balm:", [(p["handle"], avail(p)) for p in bm if "lavanille" in p["handle"] and "balm" in p["handle"]])
hom = load("houseofmammoth")
hoh = {p["handle"]: p for p in hom}
for h in ["sonder-soap", "sonder-splash", "sonder-aftershave-balm-with-pump"]:
    p = hoh.get(h)
    print(f"HoM {h}: {'ABSENT' if p is None else ('avail' if avail(p) else 'SOLD OUT')}" + (f" published={p.get('published_at')}" if p else ""))
print("HoM total:", len(hom), "avail:", sum(1 for p in hom if avail(p)))
print("HoM seaforth:", [p["handle"] for p in hom if "seaforth" in p["handle"].lower() or "seaforth" in p["title"].lower()])
cl = load("chatillonlux")
print("CL total:", len(cl), "TBD titles:", [p["title"] for p in cl if "To Be Discontinued" in p["title"]], "all avail:", all(avail(p) for p in cl if "To Be Discontinued" in p["title"]))
bs = load("blackshipgroomingco")
print("BlackShip total:", len(bs), "avail:", sum(1 for p in bs if avail(p)))
bb = load("battlebrothers")
print("BattleBros total:", len(bb), "avail:", sum(1 for p in bb if avail(p)), "| Non US:", [(p["handle"], avail(p), p["variants"][0]["price"]) for p in bb if "Non US" in p["title"]], "| sisters:", [p["handle"] for p in bb if "sister" in p["title"].lower()])
print("SKIPPED this run: Maggard (WAF 403), NA (p6/p7 WAF 403)")
