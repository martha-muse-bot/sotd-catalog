import json, time, urllib.request, urllib.parse

BASE = "https://web.archive.org/cdx/search/cdx"

def cdx(key, url, match=None, filt=None):
    q = {"url": url, "output": "json", "fl": "timestamp,original,statuscode,digest"}
    if match:
        q["matchType"] = match
    if filt:
        q["filter"] = filt
    full = BASE + "?" + urllib.parse.urlencode(q)
    last_err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(full, headers={"User-Agent": "curl/8"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.load(r)
            rows = data[1:] if isinstance(data, list) and len(data) > 1 else []
            return key, {"rows": len(rows),
                         "all": [(row[0], row[2]) for row in rows],
                         "sample_originals": [row[1] for row in rows[-3:]]}
        except Exception as e:
            last_err = e
            time.sleep(5 * (attempt + 1))
    return key, {"ERR": str(last_err)}

jobs = [
    ("old-handle/page/all-status", "stirlingsoap.com/products/sb-129-50ml-eau-de-toilette", None, None),
    ("old-handle/page/prefix", "stirlingsoap.com/products/sb-129-50ml-eau-de-toilette", "prefix", None),
    ("new-handle/page/all-status", "stirlingsoap.com/products/sb-129-eau-de-toilette", None, None),
    ("new-handle/page/prefix", "stirlingsoap.com/products/sb-129-eau-de-toilette", "prefix", None),
    ("sb129-prefix/page/all-status", "stirlingsoap.com/products/sb-129", "prefix", None),
    ("old-handle/json/all-status", "stirlingsoap.com/products/sb-129-50ml-eau-de-toilette.json", None, None),
]
out = {}
for key, url, match, filt in jobs:
    k, res = cdx(key, url, match, filt)
    out[k] = res
    print(k, res.get("rows"), res.get("all"), res.get("ERR", ""), flush=True)
json.dump(out, open("c841_sb129_unpublish_cdx_2026-12-16.json", "w"), indent=1)
print("saved", len(out))
