#!/usr/bin/env python3
"""Retry CDX for plain MINGUO handle page + classicM craters (both errored in round 2)."""
import urllib.request, urllib.parse, json, time
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
def cdx(url):
    q = "https://web.archive.org/cdx/search/cdx?url=" + urllib.parse.quote(url, safe="") + "&output=json&fl=timestamp,original,statuscode,digest&filter=statuscode:200&collapse=digest&from=20220101&to=20270101"
    req = urllib.request.Request(q, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())
for name, h in (("minguo_plain", "titanium-min-guo-shaving-brush-handle"),
                ("classicM_craters", "titanium-color-engraving-classic-m-colored-craters-brush-handle-only-handle")):
    for attempt in (1, 2, 3):
        try:
            rows = cdx("arnoshavingbrush.com/products/" + h)
            print(name, len(rows), [r[0] for r in rows[1:]])
            break
        except Exception as e:
            print(name, "attempt", attempt, "ERROR", e); time.sleep(5)
