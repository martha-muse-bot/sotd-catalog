#!/usr/bin/env python3
"""CDX: generic engraving handle product page (Oct 2024 product)."""
import json, urllib.request, urllib.parse
def cdx(url, **kw):
    q = {"url": url, "output": "json", "limit": "50", **kw}
    req = urllib.request.Request("https://web.archive.org/cdx/search/cdx?" + urllib.parse.urlencode(q),
                                 headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except Exception as e:
        return {"error": str(e)}
out = {}
out["generic_engraving"] = cdx("arnoshavingbrush.com/products/titanium-special-version-shaving-brush-handle", collapse="digest")
json.dump(out, open("c1400_cdx2.json", "w"), indent=1)
for k, v in out.items():
    if isinstance(v, dict): print(k, "ERROR", v)
    else:
        print(k, len(v)-1, "rows")
        for row in v[1:]: print("   ", row[:4])
