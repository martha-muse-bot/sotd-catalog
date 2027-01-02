#!/usr/bin/env python3
"""(1395) Per-card images from the 2022-04-04 titanium collection capture."""
import re
h = open("../c1377_titanium_replay_2027-01-01/coll_ti_20220404.html", encoding="utf-8", errors="ignore").read()
# split into card-wrapper blocks
blocks = h.split('<div class="card-wrapper')
for b in blocks[1:]:
    m = re.search(r'href="/products/([^"]+)"[^>]*>\s*\n?\s*([^<]+?)\s*\n?\s*</a>', b)
    if not m:
        continue
    href, title = m.group(1), m.group(2).strip()
    imgs = re.findall(r'src="(//cdn\.shopify\.com[^"]+)"', b)
    alts = re.findall(r'alt="([^"]+)"', b)
    print(href, "|", title)
    for im, alt in zip(imgs, alts):
        print("   ", im, "| alt:", alt)
    print()
