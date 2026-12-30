#!/usr/bin/env python3
"""(852) Q1-2024 cull diff: Stirling Shopify product sitemap Jan 7 vs Mar 30, 2024.
Saved captures: knowledge/work/c841_sitemap_2024-01-07.xml (827 locs)
                knowledge/work/c841_sitemap_2024-03-30.xml (537 locs)
Classifies removed handles: seasonal (Fall/Winter scent, returns later),
handle-migration (same product under a new handle), true cull candidate.
Also lists added handles.
Usage: python3 c852_q1_cull_diff.py
"""
import re, json, os
from urllib.parse import urlparse

W = os.path.dirname(os.path.abspath(__file__))

def locs(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        txt = f.read()
    urls = re.findall(r"<loc>(.*?)</loc>", txt)
    prods = [u for u in urls if "/products/" in u]
    return prods, len(urls)

def handle(u):
    return urlparse(u).path.split("/products/")[-1].rstrip("/")

jan, jan_all = locs(os.path.join(W, "c841_sitemap_2024-01-07.xml"))
mar, mar_all = locs(os.path.join(W, "c841_sitemap_2024-03-30.xml"))
jh = {handle(u) for u in jan}
mh = {handle(u) for u in mar}
removed = sorted(jh - mh)
added = sorted(mh - jh)
print(f"Jan 7 2024: {jan_all} locs, {len(jh)} product URLs")
print(f"Mar 30 2024: {mar_all} locs, {len(mh)} product URLs")
print(f"Removed: {len(removed)}  Added: {len(added)}  Net: {len(mh)-len(jh)}")

# also load the Apr 1 2024 + Jul 13 2024 + Feb 3 2023 + Dec 12 2023 sitemaps
# to test whether "removed" items return (seasonal) or stay gone (cull),
# and whether "added" items are new products or renames of removed ones.
def load(name):
    p = os.path.join(W, name)
    if not os.path.exists(p):
        return set()
    prods, _ = locs(p)
    return {handle(u) for u in prods}

feb23 = load("c841_sitemap_2023-02-03.xml")
dec23 = load("c841_sitemap_2023-12-12.xml")
apr24 = load("c841_sitemap_2024-04-01.xml")
jul24 = load("c841_sitemap_2024-07-13.xml")
feb25 = load("c841_sitemap_2025-02-17.xml")  # note: 429 page, likely empty
jul25 = load("c841_sitemap_2025-07-04.xml")
dec25 = load("c841_sitemap_2025-12-06.xml")
jan26 = load("c841_sitemap_2026-01-23.xml")
mar26 = load("c841_sitemap_2026-03-02.xml")

def presence(h, sets):
    return {k: (h in s) for k, s in sets.items()}

later = {"2024-04-01": apr24, "2024-07-13": jul24, "2025-07-04": jul25,
         "2025-12-06": dec25, "2026-01-23": jan26, "2026-03-02": mar26}
earlier = {"2023-02-03": feb23, "2023-12-12": dec23}

# Categorize removals:
#  - returns later (any later capture) -> seasonal or re-listed, NOT a cull
#  - never returns -> cull candidate
#  - handle-migration check: added handle shares the same stem (strip
#    known suffixes -shave-soap/-aftershave-splash/-bath-soap/-solid-cologne/-eau-de-toilette/-post-shave-balm/-shampoo/-beard-balm/-body-wash etc.)
SUFFIXES = ["-shave-soap", "-aftershave-splash", "-aftershave", "-bath-soap",
            "-solid-cologne", "-eau-de-toilette", "-post-shave-balm",
            "-shampoo", "-beard-balm", "-body-wash", "-body-lotion",
            "-shave-oil", "-pre-shave-oil", "-shaving-soap", "-soap",
            "-cologne", "-splash", "-balm", "-deodorant", "-lip-balm",
            "-beard-oil", "-beard-wash", "-hair-pomade", "-2oz", "-3oz",
            "-4oz", "-5oz", "-8oz", "-100ml", "-sample", "-samples"]

def stem(h):
    s = h
    for suf in sorted(SUFFIXES, key=len, reverse=True):
        if s.endswith(suf):
            s = s[: -len(suf)]
            break
    return s

added_stems = {stem(a): a for a in added}
removed_stems = {stem(r): r for r in removed}

cats = {"returns_later": [], "never_returns": [], "migration_pair": []}
for r in removed:
    if any(r in s for s in later.values()):
        cats["returns_later"].append(r)
    else:
        cats["never_returns"].append(r)
    st = stem(r)
    if st in added_stems and added_stems[st] != r:
        cats["migration_pair"].append((r, added_stems[st]))

print("\n== REMOVED, returns in a later capture (seasonal / re-listed, not a cull):",
      len(cats["returns_later"]))
for r in cats["returns_later"]:
    print("  ", r)
print("\n== REMOVED, never returns in any later capture (cull candidates):",
      len(cats["never_returns"]))
for r in cats["never_returns"]:
    print("  ", r)
print("\n== HANDLE-MIGRATION pairs (removed stem == added stem):",
      len(cats["migration_pair"]))
for r, a in cats["migration_pair"]:
    print(f"   {r}  ->  {a}")

print("\n== ADDED (not a migration pair):", len(added) - len(cats["migration_pair"]))
for a in added:
    if stem(a) not in removed_stems:
        print("  +", a)

out = {"jan_count": len(jh), "mar_count": len(mh), "removed": removed,
       "added": added, "returns_later": cats["returns_later"],
       "never_returns": cats["never_returns"],
       "migration_pairs": cats["migration_pair"]}
with open(os.path.join(W, "c852_q1_cull_diff_2026-12-17.json"), "w") as f:
    json.dump(out, f, indent=1)
print("\nWrote c852_q1_cull_diff_2026-12-17.json")
