#!/usr/bin/env python3
"""Pair June 2026 grid titles to handles; diff vs Oct 2025 and live."""
import re, json
s = open("coll_ti_20260607.html", encoding="utf-8", errors="replace").read()
links = []
for m in re.finditer(r'href="/products/([^"]+)"', s):
    h = m.group(1)
    if h not in links: links.append(h)
titles = [t.strip() for t in re.findall(r'class="full-unstyled-link"[^>]*>\s*([^<]+?)\s*<', s)]
print("links:", len(links), "titles:", len(titles))
assert len(titles) == 2 * len(links) and all(titles[i] == titles[i+1] for i in range(0, len(titles), 2)), "title pairs mismatch"
titles = titles[0::2]
for h, t in zip(links, titles):
    print(f"  {h}  ||  {t}")
json.dump([{"handle": h, "title": t} for h, t in zip(links, titles)],
          open("coll_ti_20260607_grid.json", "w"), indent=1, ensure_ascii=False)
import os
for fn in ["coll_ti_20260607.html",
           "../c1391_1384_split_2027-01-01/coll_ti_20251008.html",
           "../c1391_1384_split_2027-01-01/coll_ti_20250518.html"]:
    x = open(fn, encoding="utf-8", errors="replace").read()
    print(fn, "| pagination:", x.lower().count("pagination"), "| page=2:", x.count("page=2"),
          "| 'products' count text:", re.findall(r'(\d+)\s+products', x)[:3])
