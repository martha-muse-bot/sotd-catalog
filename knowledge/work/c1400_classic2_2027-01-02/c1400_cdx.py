#!/usr/bin/env python3
"""Run 2027-01-02 ~05:06 — CDX queries: titan.vip product pages; Special complete-brush page."""
import json, urllib.request, urllib.parse, time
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
out["titan_vip_wildcard"] = cdx("titan.vip/products/*", collapse="urlkey", filter="statuscode:200")
time.sleep(3)
out["titan_vip_root"] = cdx("titan.vip", collapse="digest")
time.sleep(3)
out["arno_special_complete"] = cdx("arnoshavingbrush.com/products/*special*", collapse="urlkey")
time.sleep(3)
out["arno_engraving_special"] = cdx("arnoshavingbrush.com/products/titanium-color-engraving-special-version-lunar-surface-brush-handle-only-handle", collapse="digest")
json.dump(out, open("c1400_cdx.json", "w"), indent=1)
for k, v in out.items():
    if isinstance(v, dict):
        print(k, "ERROR", v)
    else:
        print(k, len(v)-1, "rows")
        for row in v[1:8]:
            print("   ", row[:4])
