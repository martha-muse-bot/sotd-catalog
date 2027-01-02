#!/usr/bin/env python3
"""(1392) CDX round 2: the other lunar/craters product pages + plain handles."""
import urllib.request, urllib.parse, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
def cdx(url):
    q = "https://web.archive.org/cdx/search/cdx?url=" + urllib.parse.quote(url, safe="") + "&output=json&fl=timestamp,original,statuscode,digest&filter=statuscode:200&collapse=digest&from=20220101&to=20270101"
    req = urllib.request.Request(q, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())
BASE = "arnoshavingbrush.com/products/"
PAGES = {
  "palace_lunar": "titanium-color-engraving-palace-lunar-surface-brush-handle-only-handle",
  "classicL_lunar": "titanium-color-engraving-classic-l-lunar-surface-brush-handle-only-handle",
  "fc_lunar": "titanium-color-engraving-forbidden-city-lunar-surface-brush-handle-only-handle",
  "tomahawk_lunar": "titanium-color-engraving-tomahawk-lunar-surface-brush-handle-only-handle",
  "classicM_craters": "titanium-color-engraving-classic-m-colored-craters-brush-handle-only-handle",
  "fc_craters": "titanium-color-engraving-forbidden-city-colored-craters-brush-handle-only-handle",
  "palace_craters": "titanium-color-engraving-palace-colored-craters-brush-handle-only-handle",
  "minguo_plain": "titanium-min-guo-shaving-brush-handle",
  "special_plain": "titanium-special-version-shaving-brush-handle",
}
out = {}
for name, h in PAGES.items():
    try:
        rows = cdx(BASE + h)
        print(name, len(rows), [r[0] for r in rows[1:]])
        out[name] = rows
    except Exception as e:
        print(name, "ERROR", e); out[name] = []
json.dump(out, open("c1395_cdx2.json", "w"), indent=1)
