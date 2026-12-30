#!/usr/bin/env python3
"""Batch-creation guard over (860) CONFIRMED pairs + mid-2025 unlisting control test."""
import json, os, glob, re
from urllib.parse import urlparse
from collections import defaultdict

W = os.path.dirname(os.path.abspath(__file__))
mig = json.load(open(os.path.join(W, "c860_migrations_2026-12-17.json")))
cands = mig["candidates"]
st = {}
for f in sorted(glob.glob(os.path.join(W, "st?_products_2026-12-18_03.json"))):
    for p in json.load(open(f)).get("products", []):
        st[p["handle"]] = p

def core_of(h):
    for f in ["-eau-de-toilette", "-aftershave-splash", "-aftershave-balm", "-post-shave-balm",
              "-beard-pre-shave-oil", "-beard-balm", "-beard-oil", "-bath-soap", "-shampoo-bar",
              "-conditioner-bar", "-witch-hazel-aloe", "-shave-soap", "-solid-cologne-jar",
              "-solid-cologne", "-body-butter", "-body-lotion", "-hand-body-soap", "-candle",
              "-wax-melt", "-lip-balm", "-deodorant"]:
        if f in h:
            return h.split(f)[0]
    return h

by_core_date = defaultdict(set)
for h, p in st.items():
    by_core_date[(core_of(h), (p.get("created_at") or "")[:10])].add(h)

print("== CONFIRMED pairs whose new_created clusters with >=3 same-core live handles ==")
n = 0
for x in cands:
    if "CONFIRMED" not in x["verdict"]:
        continue
    nc = x.get("new_created", "")[:10]
    if not nc:
        continue
    sibs = by_core_date.get((x["core"], nc), set())
    if len(sibs) >= 3:
        n += 1
        print(f"  {x['core']} {x['format']} {x['new']} created {nc} cluster={len(sibs)} {sorted(sibs)}")
print("  total suspect:", n, "of", sum(1 for x in cands if 'CONFIRMED' in x['verdict']), "CONFIRMED")
print("== same check for LIKELY pairs (B dead, no created_at) — N/A, skipped ==")

# Control test: handles present Nov 2024 AND Oct 2025, absent ALL FOUR mid-2025 captures
CAPS = [("2024-11-08","c855_sitemap_2024-11-08.xml"),("2025-03-19","c855_sitemap_2025-03-19.xml"),
        ("2025-04-06","c855_sitemap_2025-04-06.xml"),("2025-07-04","c841_sitemap_2025-07-04.xml"),
        ("2025-08-18","c855_sitemap_2025-08-18.xml"),("2025-10-22","c855_sitemap_2025-10-22.xml")]
def handles(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    return set(urlparse(m.group(1)).path.rsplit("/products/",1)[-1]
               for m in re.finditer(r"<loc>([^<]+)</loc>", txt))
cap = {d: handles(os.path.join(W, fn)) for d, fn in CAPS}
mid = ["2025-03-19","2025-04-06","2025-07-04","2025-08-18"]
gap_handles = [h for h in cap["2024-11-08"] & cap["2025-10-22"]
               if all(h not in cap[d] for d in mid)]
print(f"\n== mid-2025 gap test: handles in Nov-2024 AND Oct-2025 but absent all 4 mid-2025 captures: {len(gap_handles)} ==")
from collections import Counter
print("  by core:", Counter(h.split("-")[0] + "-" + h.split("-")[1] if "-" in h else h for h in gap_handles).most_common(20))
print("  full list:", sorted(gap_handles))
