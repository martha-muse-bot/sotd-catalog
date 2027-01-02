#!/usr/bin/env python3
"""(1363) second pass — exact/prefix CDX queries for the SM handles.
Exact handles (from the live ARNO feed, c1362 baseline):
- Bonfire Leather: smoking-monster-tallow-base-shaving-soap-bonfire-leather
- Walnut Cookies: ...-bonfire-leather-... (copy)
- My Old Man: ...-bonfire-leather-...-1
- Temptation Orange: ...-smoked-pineapple-...
- Zen Tea: ...-temptation-orange-...-1
Gone listings to probe:
(a) smoking-monster-tallow-base-shaving-soap-smoked-pineapple (the original
    Smoked Pineapple listing Temptation Orange was copied from)
(b) smoking-monster-tallow-base-shaving-soap-temptation-orange-... (the first
    copy of Temptation Orange; Zen Tea's '-1' proves it existed)"""
import urllib.request, urllib.parse, json, time

BASE = "https://web.archive.org/cdx/search/cdx"
P = "arnoshavingbrush.com/products/smoking-monster-tallow-base-shaving-soap"
QUERIES = {
    "sm_prefix": (P, "prefix"),
    "smoked_pineapple_exact": (P + "-smoked-pineapple", "exact"),
    "temptation_copy_exact": (P + "-temptation-orange-\u7684\u526f\u672c", "exact"),
}
OUT = "/home/hatch/workspace/sotd/knowledge/work/c1366_1363_cdx_2027-01-01/"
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
