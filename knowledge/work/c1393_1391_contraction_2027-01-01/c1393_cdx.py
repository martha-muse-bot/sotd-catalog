#!/usr/bin/env python3
"""CDX for the Oct 2025 page-2 capture + any page-2 captures of the titanium collection."""
import urllib.request, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
def cdx(url, **kw):
    q = "https://web.archive.org/cdx/search/cdx?url=" + urllib.parse.quote(url, safe="") + "&output=json&fl=timestamp,original,statuscode,digest&filter=statuscode:200&collapse=digest"
    for k, v in kw.items(): q += f"&{k}={v}"
    req = urllib.request.Request(q, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())
import urllib.parse
rows = cdx("arnoshavingbrush.com/collections/titanium-shaving-brush?page=2", **{"from": "20250101", "to": "20270101"})
print("page=2 captures:", len(rows))
for r in rows: print("  ", r)
rows2 = cdx("arnoshavingbrush.com/collections/titanium-shaving-brush*", **{"from": "20250101", "to": "20270101"})
print("wildcard captures:", len(rows2))
for r in rows2: print("  ", r)
json.dump({"page2": rows, "wildcard": rows2}, open("c1393_cdx.json", "w"), indent=1)
