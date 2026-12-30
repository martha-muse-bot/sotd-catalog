#!/usr/bin/env python3
"""Focused watch details for the SOTD learner run, from one suffix's snapshots.
Usage: watch_details_dr.py <suffix> <date>
Prints the per-watch specifics prior runs report (balm census, Sessions,
Hua, Tusk variants, Figarose, Mull/Snippid, Battle Brothers, CL TBD titles).
"""
import json, sys, os, glob

D = os.path.expanduser("~/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots")
suf, date = sys.argv[1], sys.argv[2]

def load(store, pages=None):
    out = []
    if pages is None:
        with open(os.path.join(D, f"{store}_products_{date}{suf}.json")) as f:
            out = json.load(f)["products"]
    else:
        for p in pages:
            with open(os.path.join(D, f"{store}_products_{date}{suf}_p{p}.json")) as f:
                out.extend(json.load(f)["products"])
    return out

def avail(p):
    return any(v.get("available") for v in p.get("variants", []))

def by_handle(prods, h):
    for p in prods:
        if p["handle"] == h:
            return p
    return None

def price(p):
    return sorted({str(v.get("price")) for v in p.get("variants", [])})

bm = load("barristerandmann")
hom = load("houseofmammoth")
cl = load("chatillonlux")
bs = load("blackshipgroomingco")
bb = load("battlebrothers")
na = load("nakedarmor", range(1, 8))
mg = load("maggardrazors", range(1, 15)) if __import__("os").path.exists(os.path.join(D, "maggardrazors_products_2026-11-23ds_p1.json")) else []

print("== B&M ==")
balms = [p for p in bm if "balm" in p["handle"]]
print("balm census:", len(balms), "| avail:", sorted(p["handle"] for p in balms if avail(p)))
sess = [p for p in bm if "sessions" in p["handle"]]
for p in sorted(sess, key=lambda x: x["handle"]):
    print(" sessions:", p["handle"], "avail" if avail(p) else "SOLD OUT", price(p))
hua = [p for p in bm if "hua" in (p.get("body_html") or "").lower() or "hua" in p["handle"]]
print("Hua body-level mentions:", len(hua))
print("newest created:", max(p["created_at"] for p in bm))
print("bulk updated_at sample:", sorted({p["updated_at"] for p in bm})[-1])

print("== CL wind-down ==")
for p in cl:
    t = p["title"]
    if "To Be Discontinued" in t:
        print(" TBD:", t, "avail" if avail(p) else "SOLD OUT", price(p))
print("CL total:", len(cl))

print("== Black Ship ==")
fv = [p for p in bs if "final" in p["handle"].lower() or "voyage" in p["handle"].lower()]
for p in fv:
    print(" final-voyage:", p["handle"], "avail" if avail(p) else "SOLD OUT", price(p))
print("latest created:", max(p["created_at"] for p in bs))

print("== Battle Brothers ==")
for p in bb:
    if "non us" in p["title"].lower():
        print(" watch:", p["handle"], "|", p["title"], "avail" if avail(p) else "SOLD OUT", price(p))
print("total products:", len(bb), "| any 'sister' in catalog:",
      any("sister" in (p["title"] + p["handle"]).lower() for p in bb))

print("== HoM ==")
tusk = by_handle(hom, "tusk-shave-soap-sample")
if tusk:
    vs = [(v["title"], v.get("available")) for v in tusk.get("variants", [])]
    print("Tusk variants:", len(vs), "| avail:", sorted(t for t, a in vs if a))
else:
    print("Tusk sample handle NOT FOUND")
for h in ["sonder-soap", "sonder-splash", "sonder-aftershave-balm-with-pump",
          "kryptonite-shaving-soap", "kryptonite-2-aftershave-splash",
          "mull-shaving-soap", "mull-aftershave-splash", "mull-perfume"]:
    p = by_handle(hom, h)
    print(f" {h}:", "ABSENT" if p is None else ("avail" if avail(p) else "SOLD OUT"))
snip = [p for p in hom if "snippid" in p["handle"] and "brush" in p["handle"]]
print("Snippid brushes:", len(snip), "avail:", [p["handle"] for p in snip if avail(p)])
print("HoM bulk updated_at:", sorted({p["updated_at"] for p in hom})[-1])

print("== Naked Armor ==")
for h in ["barrister-and-mann-figarose-aftershave-splash", "barrister-and-mann-figarose-shaving-soap-omnibus-base", "barrister-and-mann-samhain-aftershave-splash"]:
    p = by_handle(na, h)
    print(f" {h}:", "ABSENT" if p is None else ("avail " + str(price(p)) if avail(p) else "SOLD OUT"))
hb = [p for p in na if "hand" in p["handle"] and "body" in p["handle"] and "barrister" in p["handle"]]
print("B&M Hand & Body listings:", len(hb))

print("== Maggard ==")
mbalms = [p for p in mg if "barrister-and-mann" in p["handle"] and "balm" in p["handle"]]
print("B&M balm census:", len(mbalms), "| avail:", sorted(p["handle"] for p in mbalms if avail(p)))
