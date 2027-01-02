#!/usr/bin/env python3
"""CDX for arnoshavingbrush.com/products.json captures (any limit) around Oct 2025."""
import urllib.request, urllib.parse, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
q = ("https://web.archive.org/cdx/search/cdx?url=" + urllib.parse.quote("arnoshavingbrush.com/products.json*", safe="")
     + "&output=json&fl=timestamp,original,statuscode,digest&filter=statuscode:200&from=20250101&to=20270101&collapse=digest")
req = urllib.request.Request(q, headers=UA)
with urllib.request.urlopen(req, timeout=60) as r:
    rows = json.loads(r.read())
print("products.json captures:", len(rows)-1)
for row in rows: print("  ", row)
json.dump(rows, open("c1393_cdx2.json","w"), indent=1)
