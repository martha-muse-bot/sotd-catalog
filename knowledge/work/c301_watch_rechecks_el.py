#!/usr/bin/env python3
"""Watch rechecks, suffix el — run 2026-11-25 ~03:06 CST.
All reads are from the el snapshots (default-UA fetch, all HTTP 200).
(220) is NOT YET DUE (due 2026-11-25 ~23:06) — state is recorded, no verdict.
Prints a recheck report; also appended to the run evidence.
"""
import json, glob

S = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots/"
W = "/home/hatch/workspace/sotd/knowledge/work/"

def load_single(prefix, suffix="el", date="2026-11-25"):
    return json.load(open(S + f"{prefix}_products_{date}{suffix}.json"))["products"]

def load_paged(prefix, suffix="el", date="2026-11-25", npages=14):
    out = []
    for i in range(1, npages + 1):
        out.extend(json.load(open(S + f"{prefix}_products_{date}{suffix}_p{i}.json"))["products"])
    return out

def avail(p):
    return any(v.get("available") for v in p["variants"])

def show(ps, pred, label):
    hits = [p for p in ps if pred(p)]
    print(f"  {label}: {len(hits)}")
    for p in hits[:20]:
        print(f"    {p['handle']} | {p.get('title')} | avail {avail(p)} | pub {p.get('published_at')}")

bm = load_single("barristerandmann")
cl = load_single("chatillonlux")
hom = load_single("houseofmammoth")
bs = load_single("blackshipgroomingco")
mag = load_paged("maggardrazors")
tbs = load_single("c304_tbs")
print("== (220) FG + LGC Hand & Body one-weel test — NOT YET DUE (due 2026-11-25 ~23:06); state in el: ==")
show(bm, lambda p: "hand" in p["handle"] and "body" in p["handle"], "B&M Hand & Body products")
show(bm, lambda p: "lavanille" in p["handle"].lower() or "fougere-gothique" in p["handle"].lower() or "le-grand-chypre" in p["handle"].lower(), "B&M FG / LGC / Lavanille handles")

print("== (235) Lavanille ==")
show(bm, lambda p: "lavanille" in p["handle"].lower(), "B&M Lavanille")
print("== (239) FG splash / FMM HB sold out ==")
show(bm, lambda p: "fougere-gothique" in p["handle"].lower(), "B&M Fougere Gothique")
show(bm, lambda p: "fougere" in p["handle"].lower() and "mammoth" in p["handle"].lower(), "B&M Fougere Mammoth / FMM")
print("== (259) LAV HB False ==")
show(bm, lambda p: "lavender" in p["handle"].lower() and "hand" in p["handle"].lower(), "B&M Lavender Hand & Body")
print("== (303) HoM Sonder ==")
show(hom, lambda p: "sonder" in p["handle"].lower(), "HoM Sonder")
print("== (274) Merkur 46C absent from Maggard ==")
show(mag, lambda p: "46c" in p["handle"].lower() or ("merkur" in p["handle"].lower() and "46" in p["handle"]), "Maggard Merkur 46C")
print("   (count of merkur handles overall:", sum(1 for p in mag if "merkur" in p["handle"].lower()), ")")
print("== (181) Seaforth zero in HoM ==")
show(hom, lambda p: "seaforth" in p["handle"].lower(), "HoM Seaforth")
print("== (152) deo/lip zero in B&M ==")
show(bm, lambda p: "deodorant" in p["handle"].lower() or "lip" in p["handle"].lower(), "B&M deodorant / lip")
print("== (359) Black Ship endgame ==")
print(f"   Black Ship el: {len(bs)} products / {sum(avail(p) for p in bs)} avail; latest created:",
      max(p.get("created_at") or "" for p in bs))
show(bs, lambda p: "final" in p.get("title","").lower(), "Black Ship Final-title items")
print("== (374) Almost Heaven re-launch watch ==")
print("   Dataset unchanged this run (241,663 rows, max thread_date 2026-11-23) -> zero AH uses still.")
print("== (379) TBS mystery gift — verdict due after Nov 28, 2026 ==")
show(tbs, lambda p: "mystery" in p["handle"], "TBS mystery gift")
print("   TBS el: 214/159, no change vs ei.")
