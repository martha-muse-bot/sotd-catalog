#!/usr/bin/env python3
"""(1392) CDX for the three Mar-2025 per-shape lunar product pages + .js endpoints."""
import urllib.request, urllib.parse, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
def cdx(url, **kw):
    q = "https://web.archive.org/cdx/search/cdx?url=" + urllib.parse.quote(url, safe="") + "&output=json&fl=timestamp,original,statuscode,digest&filter=statuscode:200&collapse=digest"
    for k, v in kw.items(): q += f"&{k}={v}"
    req = urllib.request.Request(q, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())
BASE = "arnoshavingbrush.com/products/"
PAGES = {
  "classicM_lunar_copy": "titanium-color-engraving-classic-m-lunar-surface-brush-handle-only-handle-%E5%A4%8D%E5%88%B6",
  "minguo_lunar": "titanium-color-engraving-minguo-lunar-surface-brush-handle-only-handle",
  "special_lunar": "titanium-color-engraving-special-version-lunar-surface-brush-handle-only-handle",
  "classicM_craters": "titanium-color-engraving-classic-m-colored-craters-brush-handle-only-handle",
  "palace_vangogh": "titanium-color-engraving-van-gogh-starry-night-brush-handle-only-handle-2",
}
out = {}
for name, h in PAGES.items():
    try:
        rows = cdx(BASE + h, **{"from": "20220101", "to": "20270101"})
        print(name, len(rows), [r[0] for r in rows[1:]] if rows else [])
        out[name] = rows
    except Exception as e:
        print(name, "ERROR", e); out[name] = []
    try:
        rowsjs = cdx(BASE + h + ".js", **{"from": "20220101", "to": "20270101"})
        print(name + ".js", len(rowsjs), [r[0] for r in rowsjs[1:]] if rowsjs else [])
        out[name + "_js"] = rowsjs
    except Exception as e:
        print(name + ".js", "ERROR", e); out[name + "_js"] = []
json.dump(out, open("c1395_cdx.json", "w"), indent=1)
