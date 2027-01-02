#!/usr/bin/env python3
"""Parse the three lunar product-page captures: title, description, images, variants."""
import re, json, html
for name in ("classicM_copy_20250419", "minguo_20250419", "special_20250419"):
    h = open(f"{name}.html", encoding="utf-8", errors="replace").read()
    print("=" * 100)
    print(name, "bytes", len(h))
    m = re.search(r"<title>(.*?)</title>", h, re.S)
    print("TITLE:", html.unescape(m.group(1)).strip() if m else None)
    # og:image
    print("OG:", re.findall(r'property="og:image" content="([^"]+)"', h))
    # description: product description block
    dm = re.search(r'class="product__description[^"]*"[^>]*>(.*?)</div>', h, re.S)
    if dm:
        txt = re.sub(r"<[^>]+>", " ", dm.group(1))
        txt = html.unescape(re.sub(r"\s+", " ", txt)).strip()
        print("DESC:", txt[:2000])
    else:
        print("DESC: NOT FOUND via product__description")
        # fallback: find "Description" heading area
        for pat in (r'description',):
            pass
    # all cdn image files
    imgs = sorted(set(re.findall(r'cdn/shop/files/([A-Za-z0-9_\-\.]+)\?v=(\d+)', h)))
    print("IMAGES:", imgs)
    # variant titles from web-pixels or JSON
    vt = sorted(set(re.findall(r'"title":"([^"]*For23/24 kont[^"]*)"', h)))
    print("VARIANT TITLES:", vt)
    # product id
    print("PROD IDS:", sorted(set(re.findall(r'"product":\{"id":(\d+)', h)))[:5])
    print("VARIANT IDS:", sorted(set(re.findall(r'"id":(\d+),"image"', h)))[:8])
    # media gallery JSON: look for "media" array
    mm = re.search(r'"media":\[(.*?)\]\s*,\s*"', h, re.S)
    if mm:
        print("MEDIA SNIP:", mm.group(1)[:800])
