#!/usr/bin/env python3
"""Grid titles/links/prices for the 2026-06-07 titanium collection capture; align with JSON products."""
import re
s = open("coll_ti_20260607.html", encoding="utf-8", errors="replace").read()
links = []
for m in re.finditer(r'href="/products/([^"]+)"', s):
    h = m.group(1)
    if h not in links: links.append(h)
titles = re.findall(r'card-information__text[^>]*>\s*([^<]+?)\s*<', s)
froms = re.findall(r'From \$([\d.]+) USD', s)
prices = re.findall(r'\$([\d.]+) USD', s)
print("grid_links:", len(links))
for h in links: print("  ", h)
print("grid_titles:", len(titles))
for t in titles: print("  ", repr(t))
print("grid_froms:", froms)
print("all $USD occurrences:", len(prices), prices[:40])
# occurrences of key strings
for needle in ["Van Gogh", "复制", "Tomahawk", "MINGUO", "Classic-M", "Palace", "colored craters", "lunar"]:
    print(f"{needle!r}: {s.count(needle)} occurrences")
