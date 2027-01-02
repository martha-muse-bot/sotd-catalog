#!/usr/bin/env python3
"""(1395) CDX for the 2022 Classic/Chubby/Palace complete-brush product pages."""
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
  "classic_2022": "arno-28mm-candied-haws-titanium-shaving-brush",
  "chubby_2022": "arno-28mm-chubby-titanium-shaving-brush",
  "palace_2022": "arno-28mm-palace-titanium-shaving-brush",
  "classic_2022_dash": "arno-28mm-candied-haws-titanium-shaving-brush-",
  "chubby_2022_dash": "arno-28mm-chubby-titanium-shaving-brush-",
  "palace_2022_dash": "arno-28mm-palace-titanium-shaving-brush-",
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
json.dump(out, open("c1396_cdx.json", "w"), indent=1)
