#!/usr/bin/env python3
"""Extract description size-lines + images from the 3 new captures."""
import re, html
for name in ("classicM_craters_20251008", "palace_lunar_20251008", "special_plain_20250326"):
    h = open(f"{name}.html", encoding="utf-8", errors="replace").read()
    print("=" * 100)
    print(name, "bytes", len(h))
    m = re.search(r"<title>(.*?)</title>", h, re.S)
    print("TITLE:", html.unescape(m.group(1)).strip() if m else None)
    dm = re.search(r'class="product__description[^"]*"[^>]*>(.*?)</div>', h, re.S)
    if dm:
        txt = html.unescape(re.sub(r"<[^>]+>", "\n", dm.group(1)))
        lines = [l.strip() for l in txt.splitlines() if l.strip()]
        for i, l in enumerate(lines):
            print(f"  {i:02d} {l}")
    else:
        print("DESC: NOT FOUND")
    imgs = sorted(set(re.findall(r'cdn/shop/files/([A-Za-z0-9_\-\.]+)\?v=(\d+)', h)))
    print("IMAGES:", imgs)
