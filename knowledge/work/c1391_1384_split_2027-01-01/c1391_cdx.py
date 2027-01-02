#!/usr/bin/env python3
"""CDX queries for (1384): titanium collection + engraving product page captures."""
import urllib.request, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
def cdx(url, **kw):
    q = "https://web.archive.org/cdx/search/cdx?url=" + urllib.parse.quote(url, safe="") + "&output=json&fl=timestamp,original,statuscode,digest&collapse=digest"
    for k, v in kw.items():
        q += f"&{k}={v}"
    req = urllib.request.Request(q, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            rows = json.load(r)
        print(f"CDX {url} -> {len(rows)-1} rows")
        for row in rows[1:]:
            print("  ", row)
        return rows
    except Exception as e:
        print(f"CDX {url} FAILED: {e}")
        return None
import urllib.parse
cdx("arnoshavingbrush.com/collections/titanium-shaving-brush")
cdx("arnoshavingbrush.com/products/titanium-engraving*")
