#!/usr/bin/env python3
"""Follow-ups: Dougong published!=created cases; Meiping 'Calm' duplicate;
early-listing title inventory."""
import json, glob
prods = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/knowledge/work/c1287_starry_sky_2026-12-30/oumo_products_p*.json")):
    prods += json.load(open(f))["products"]

vessels = ["Wusha", "Zhanjiao", "Meiping", "Dougong", "Yuxi"]
def vessel_of(p):
    for v in vessels:
        if v.lower() in p["title"].lower():
            return v
    return None

print("== Dougong early listings where published date != created date:")
for p in prods:
    if vessel_of(p) == "Dougong" and p["created_at"] < "2026-12-22" and p.get("published_at","")[:10] != p["created_at"][:10]:
        print(f"  created {p['created_at']} pub {p.get('published_at')} | {p['title']} | variants={len(p['variants'])} prices={sorted(set(v['price'] for v in p['variants']))} avail={sum(1 for v in p['variants'] if v['available'])} tags={p.get('tags')}")

print("\n== Meiping 'Calm' listings:")
for p in prods:
    if vessel_of(p) == "Meiping" and "calm" in p["title"].lower():
        print(f"  created {p['created_at']} pub {p.get('published_at')} | {p['title']} | handle={p['handle']} | variants={len(p['variants'])} avail={sum(1 for v in p['variants'] if v['available'])} tags={p.get('tags')}")

print("\n== All pre-Dec-22 vessel listings (title inventory):")
for v in vessels:
    ps = [p for p in prods if vessel_of(p) == v and p["created_at"] < "2026-12-22"]
    print(f"  {v} ({len(ps)}):")
    for p in sorted(ps, key=lambda x: x["created_at"]):
        print(f"    {p['created_at'][:10]} pub {p.get('published_at','')[:10]} | {p['title']} | ${sorted(set(x['price'] for x in p['variants']))[0]} | {len(p['variants'])}v {sum(1 for x in p['variants'] if x['available'])}avail | tags={p.get('tags')}")

print("\n== 'Ming' in body only (title has no vessel name):")
n = 0
for p in prods:
    if "ming" in p.get("body_html","").lower() and not vessel_of(p):
        n += 1
        if n <= 10:
            print(f"  {p['created_at'][:10]} | {p['title']}")
print("  total body-only Ming mentions:", n)

print("\n== Dec 22-23 bulk: published dates:")
from collections import Counter
bulk = [p for p in prods if vessel_of(p) and p["created_at"] >= "2026-12-22"]
print("  created:", dict(sorted(Counter(p['created_at'][:10] for p in bulk).items())))
print("  published:", dict(sorted(Counter(p.get('published_at','')[:10] for p in bulk).items())))
