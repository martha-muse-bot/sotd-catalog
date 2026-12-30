import json, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

BASE = "https://web.archive.org/cdx/search/cdx"
HANDLES = {
 "d-503": ["d-503-shave-soap","d-503-aftershave-splash","d-503-aftershave-splash-100ml",
   "d-503-50ml-eau-de-toilette","d-503-5ml-eau-de-toilette","d-503-post-shave-balm",
   "d-503-bath-soap","d-503-shampoo-bar","d-503-beard-balm","d-503-beard-balm-2oz",
   "d-503-beard-balm-1-2oz","d-503-beard-pre-shave-oil","d-503-solid-cologne",
   "d-503-candle","d-503-wax-melt","d-503-conditioner-bar","d-503-shave-soap-aftershave-splash"],
 "sb-129": ["sb-129-50ml-eau-de-toilette","sb-129-eau-de-toilette","sb-129-shave-soap",
   "sb-129-shave-soap-3oz","sb-129-aftershave-splash","sb-129-body-butter",
   "sb-129-body-lotion","sb-129-conditioner-bar","sb-129-shampoo-bar"],
}
def cdx(job):
    key, url, match = job
    q = {"url": url, "output": "json", "filter": "statuscode:200",
         "fl": "timestamp,original,statuscode"}
    if match == "prefix":
        q["matchType"] = "prefix"
    full = BASE + "?" + urllib.parse.urlencode(q)
    last_err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(full, headers={"User-Agent": "curl/8"})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.load(r)
            ts = [row[0] for row in data[1:]] if isinstance(data, list) and len(data) > 1 else []
            return key, {"rows": len(ts), "first": ts[0] if ts else None,
                         "last": ts[-1] if ts else None, "all": ts,
                         "sample_originals": [row[1] for row in data[1:][-3:]] if isinstance(data, list) else []}
        except Exception as e:
            last_err = e; time.sleep(4 * (attempt + 1))
    return key, {"ERR": str(last_err)}

jobs = []
for fam, hs in HANDLES.items():
    for h in hs:
        jobs.append((f"{fam}/{h}/page", f"stirlingsoap.com/products/{h}", "exact"))
        jobs.append((f"{fam}/{h}/json", f"stirlingsoap.com/products/{h}.json", "prefix"))

out = {}
with ThreadPoolExecutor(max_workers=5) as ex:
    for key, res in ex.map(cdx, jobs):
        out[key] = res
        print(key, res.get("rows"), res.get("first"), "->", res.get("last"), res.get("ERR",""), flush=True)
json.dump(out, open("c836_c837_cdx_2026-12-16.json", "w"), indent=1)
print("saved", len(out))
