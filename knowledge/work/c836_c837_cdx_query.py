import json, time, urllib.request, urllib.parse

BASE = "https://web.archive.org/cdx/search/cdx"
HANDLES = {
 "d-503": ["d-503-shave-soap","d-503-aftershave-splash","d-503-aftershave-splash-100ml",
   "d-503-50ml-eau-de-toilette","d-503-5ml-eau-de-toilette","d-503-post-shave-balm",
   "d-503-bath-soap","d-503-shampoo-bar","d-503-beard-balm","d-503-beard-balm-2oz",
   "d-503-beard-balm-1-2oz","d-503-beard-pre-shave-oil","d-503-solid-cologne",
   "d-503-candle","d-503-wax-melt","d-503-conditioner-bar","d-503-shave-soap-aftershave-splash"],
 "sb-129": ["sb-129-50ml-eau-de-toilette","sb-129-shave-soap","sb-129-shave-soap-3oz",
   "sb-129-aftershave-splash","sb-129-body-butter","sb-129-body-lotion",
   "sb-129-conditioner-bar","sb-129-shampoo-bar"],
}
def cdx(url, match):
    q = {"url": url, "output": "json", "filter": "statuscode:200",
         "fl": "timestamp,original,statuscode,digest", "collapse": "digest"}
    if match == "prefix":
        q["matchType"] = "prefix"
    full = BASE + "?" + urllib.parse.urlencode(q)
    last_err = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(full, headers={"User-Agent": "curl/8"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            last_err = e; time.sleep(5 * (attempt + 1))
    return {"ERR": str(last_err)}

out = {}
for fam, hs in HANDLES.items():
    for h in hs:
        for kind, url, match in [
            ("page", f"stirlingsoap.com/products/{h}", "exact"),
            ("json", f"stirlingsoap.com/products/{h}.json", "prefix"),
        ]:
            key = f"{fam}/{h}/{kind}"
            out[key] = cdx(url, match)
            ts = [r[0] for r in out[key]] if isinstance(out[key], list) else []
            print(key, "rows:", len(ts), "first:", ts[1] if len(ts) > 1 else None, "last:", ts[-1] if ts else None, flush=True)
            time.sleep(1)
json.dump(out, open("c836_c837_cdx_2026-12-16.json", "w"), indent=1)
print("saved")
