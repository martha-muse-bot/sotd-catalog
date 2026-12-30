#!/usr/bin/env python3
"""(855) Wayback grid-fill retry, CORRECTED.
Lesson from the 05:06 run + this run: the sitemap captures are of the
EXACT original URL https://www.stirlingsoap.com/sitemap_products_1.xml
?from=11443774150&to=<id> (www host + Shopify from/to range params).
Fetching the bare/non-www URL 404s on Wayback id_ (the 05:06 script's
failure mode). Originals pinned via CDX prefix queries 2026-12-17.
Wayback is flaky (000 / 429 = 1,867-byte HTML): 5 attempts, 20-40s gaps.
"""
import time, urllib.request, urllib.error, os, json

W = os.path.dirname(os.path.abspath(__file__))
JOBS = [
    ("20241108010017", "8689378328744", "c855_sitemap_2024-11-08.xml"),
    ("20250319015106", "8842732732584", "c855_sitemap_2025-03-19.xml"),
    ("20250406090813", "8890826162344", "c855_sitemap_2025-04-06.xml"),
    ("20250818235353", "9069307855016", "c855_sitemap_2025-08-18.xml"),
    ("20250925154114", "9118310564008", "c855_sitemap_2025-09-25.xml"),
    ("20251022105942", "9155224043688", "c855_sitemap_2025-10-22.xml"),
]
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}
results = {}
for ts, to, fname in JOBS:
    path = os.path.join(W, fname)
    if os.path.exists(path) and os.path.getsize(path) > 10000:
        print(ts, "already saved, skip", flush=True)
        results[ts] = "already"
        continue
    url = (f"https://web.archive.org/web/{ts}id_/https://www.stirlingsoap.com/"
           f"sitemap_products_1.xml?from=11443774150&to={to}")
    ok = False
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            print(ts, "HTTP", r.status, "bytes", len(data), flush=True)
            if len(data) > 10000 and data.lstrip().startswith(b"<?xml"):
                open(path, "wb").write(data)
                print(ts, "SAVED", fname, "locs:", data.count(b"<loc>"), flush=True)
                ok = True
                break
            else:
                print(ts, "NOT a sitemap (429 page?), retry", flush=True)
        except Exception as e:
            print(ts, "ERR", repr(e), flush=True)
        time.sleep(20 * (attempt + 1))
    results[ts] = "saved" if ok else "FAILED"
    if not ok:
        print(ts, "FAILED after retries", flush=True)
    time.sleep(30)
print(json.dumps(results))
