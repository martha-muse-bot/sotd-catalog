#!/usr/bin/env python3
"""(854) Fetch missing Stirling sitemap captures Apr 2024 - Mar 2026.
Timestamps from CDX sitemap-products-prefix list (c841_sitemap_cdx_2026-12-16.json).
Wayback 429s: space requests ~30s, retry up to 3x, save raw; a 1,867-byte
HTML page is a 429, not a sitemap.
"""
import time, urllib.request, os

W = os.path.dirname(os.path.abspath(__file__))
JOBS = [
    ("20241108010017", "c854_sitemap_2024-11-08.xml"),
    ("20250319015106", "c854_sitemap_2025-03-19.xml"),
    ("20250406090813", "c854_sitemap_2025-04-06.xml"),
    ("20250818235353", "c854_sitemap_2025-08-18.xml"),
    ("20250925154114", "c854_sitemap_2025-09-25.xml"),
    ("20251022105942", "c854_sitemap_2025-10-22.xml"),
]
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}
for ts, fname in JOBS:
    path = os.path.join(W, fname)
    if os.path.exists(path) and os.path.getsize(path) > 10000:
        print(ts, "already saved, skip", flush=True)
        continue
    url = f"https://web.archive.org/web/{ts}id_/https://stirlingsoap.com/sitemap_products_1.xml"
    ok = False
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            print(ts, "HTTP", r.status, "bytes", len(data), flush=True)
            if len(data) > 10000 and data.lstrip().startswith(b"<?xml"):
                open(path, "wb").write(data)
                print(ts, "SAVED", fname, flush=True)
                ok = True
                break
            else:
                print(ts, "NOT a sitemap (429 page?), retry", flush=True)
        except Exception as e:
            print(ts, "ERR", repr(e), flush=True)
        time.sleep(20 * (attempt + 1))
    if not ok:
        print(ts, "FAILED after retries", flush=True)
    time.sleep(30)
print("done")
