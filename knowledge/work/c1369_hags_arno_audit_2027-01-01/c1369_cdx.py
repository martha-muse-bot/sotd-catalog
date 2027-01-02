#!/usr/bin/env python3
"""(1366)/(1367) CDX queries: HAGS listing handle + SM prefix re-pull (new captures?)."""
import urllib.request, urllib.parse, json, time
BASE = "https://web.archive.org/cdx/search/cdx"
P = "arnoshavingbrush.com/products/smoking-monster-tallow-base-shaving-soap"
HAGS = P + "-bonfire-leather-\u7684\u526f\u672c-2"
QUERIES = {
    "hags_exact": (HAGS, "exact"),
    "sm_prefix": (P, "prefix"),
}
OUT = "/home/hatch/workspace/sotd/knowledge/work/c1369_hags_arno_audit_2027-01-01/"
for name, (url, mt) in QUERIES.items():
    q = {"url": url, "matchType": mt, "output": "json",
         "fl": "timestamp,original,digest,statuscode",
         "filter": "statuscode:200", "collapse": "digest", "limit": "1000"}
    full = BASE + "?" + urllib.parse.urlencode(q)
    try:
        req = urllib.request.Request(full, headers={"User-Agent": "Mozilla/5.0 (learner research)"})
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read().decode("utf-8", "replace")
        rows = json.loads(body)
        print(f"{name}: HTTP 200, {len(rows)-1 if rows else 0} rows", flush=True)
        json.dump(rows, open(OUT + f"cdx_{name}.json", "w"), indent=1)
        for row in (rows[1:] if rows else []):
            print("   ", row, flush=True)
    except Exception as e:
        print(f"{name}: FAILED {e}", flush=True)
    time.sleep(5)
