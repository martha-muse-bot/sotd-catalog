#!/usr/bin/env python3
"""Run 2027-01-02 ~09:06 — CDX rechecks for (1393) Van Gogh handle-2 product page
(titan.vip) and (1394) Oct 2025 titanium collection page-2 (arnoshavingbrush.com)."""
import urllib.request, urllib.parse, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
def cdx(url, **kw):
    q = "https://web.archive.org/cdx/search/cdx?url=" + urllib.parse.quote(url, safe="") + "&output=json&fl=timestamp,original,statuscode,digest&filter=statuscode:200&collapse=digest"
    for k, v in kw.items(): q += f"&{k}={v}"
    req = urllib.request.Request(q, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())
out = {}
# (1393) Palace Van Gogh Starry Night, handle-2 — titan.vip product page
vg = "titan.vip/products/titanium-color-engraving-van-gogh-starry-night-brush-handle-only-handle-2"
try:
    rows = cdx(vg, **{"from": "20250101", "to": "20270101"})
    print("(1393) Van Gogh handle-2 exact captures:", len(rows))
    for r in rows: print("  ", r)
    out["vg_exact"] = rows
except Exception as e:
    print("(1393) exact query FAILED:", repr(e)); out["vg_exact"] = "ERROR " + repr(e)
try:
    rows = cdx("titan.vip/products/titanium-color-engraving-van-gogh-starry-night*", **{"from": "20250101", "to": "20270101"})
    print("(1393) Van Gogh wildcard captures:", len(rows))
    for r in rows: print("  ", r)
    out["vg_wild"] = rows
except Exception as e:
    print("(1393) wildcard query FAILED:", repr(e)); out["vg_wild"] = "ERROR " + repr(e)
# (1394) Oct 2025 titanium collection page 2
try:
    rows = cdx("arnoshavingbrush.com/collections/titanium-shaving-brush?page=2", **{"from": "20250101", "to": "20270101"})
    print("(1394) page=2 captures:", len(rows))
    for r in rows: print("  ", r)
    out["page2"] = rows
except Exception as e:
    print("(1394) page-2 query FAILED:", repr(e)); out["page2"] = "ERROR " + repr(e)
json.dump(out, open("c1405_cdx.json", "w"), indent=1)
print("saved c1405_cdx.json")
