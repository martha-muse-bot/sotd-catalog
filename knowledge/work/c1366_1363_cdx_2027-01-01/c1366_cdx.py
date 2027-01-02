#!/usr/bin/env python3
"""Run 2027-01-01 ~03:06 — (1363) CDX for ARNO Smoking Monster handles via urllib.
Handles: smoked-pineapple (gone), temptation-orange-... (intermediate copy),
plus the five live SM listings for context. Prefix queries only (mid-URL
wildcards return spurious 0 rows per the 2026-12-30 method note)."""
import urllib.request, urllib.parse, json, time, sys

BASE = "https://web.archive.org/cdx/search/cdx"
QUERIES = {
    "smoked_pineapple": "arnoshavingbrush.com/products/*smoked-pineapple*",
    "temptation_orange": "arnoshavingbrush.com/products/*temptation-orange*",
    "sm_all": "arnoshavingbrush.com/products/*smoking*",
    "arno_products_prefix": "arnoshavingbrush.com/products/*",
}
OUT = "/home/hatch/workspace/sotd/knowledge/work/c1366_1363_cdx_2027-01-01/"
for name, urlpat in QUERIES.items():
    q = {"url": urlpat, "output": "json", "fl": "timestamp,original,digest,statuscode",
         "filter": "statuscode:200", "collapse": "digest", "limit": "500"}
    full = BASE + "?" + urllib.parse.urlencode(q)
    try:
        req = urllib.request.Request(full, headers={"User-Agent": "Mozilla/5.0 (learner research)"})
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read().decode("utf-8", "replace")
        rows = json.loads(body)
        print(f"{name}: HTTP 200, {len(rows)-1 if rows else 0} rows", flush=True)
        json.dump(rows, open(OUT + f"cdx_{name}.json", "w"), indent=1)
        for row in (rows[1:] if rows else [])[:40]:
            print("   ", row, flush=True)
    except Exception as e:
        print(f"{name}: FAILED {e}", flush=True)
    time.sleep(5)
