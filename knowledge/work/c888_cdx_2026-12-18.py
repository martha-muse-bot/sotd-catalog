#!/usr/bin/env python3
"""(888) CDX prefix first-capture for old balm/splash handles of the 9 flagged scents."""
import json, subprocess, time

HANDLES = [
    # old beard-balm handles, 2020-09-04 batch scents
    "deep-blue-sea-beard-balm-1-2oz", "deep-blue-sea-beard-balm-2oz",
    "margaritas-in-the-arctic-beard-balm-1-2oz", "margaritas-in-the-arctic-beard-balm-2oz",
    "sandpiper-beard-balm-1-2oz", "sandpiper-beard-balm-2oz",
    # old beard-balm handles, 2023-11-01/08 batch scents
    "campania-beard-balm-1-2oz", "campania-beard-balm-2oz",
    "christmas-eve-beard-balm-1-2oz", "christmas-eve-beard-balm-2oz",
    "oro-valley-beard-balm-1-2oz", "oro-valley-beard-balm-2oz",
    "sandalwood-beard-balm-1-2oz", "sandalwood-beard-balm-2oz",
    # old splash handles of the launch-cluster scents, for the evergreen/candy-cane check
    "evergreen-forest-aftershave-splash-2oz", "evergreen-forest-100ml-aftershave-splash",
    "candy-cane-100ml-aftershave-splash",
]
out = {}
for h in HANDLES:
    url = (f"https://web.archive.org/cdx/search/cdx?url=stirlingsoap.com/products/{h}*"
           f"&output=json&filter=statuscode:200&collapse=timestamp:8&limit=50")
    res = None
    for attempt in range(2):
        try:
            r = subprocess.run(["curl", "-s", "-m", "20", url],
                               capture_output=True, text=True, timeout=25)
            txt = r.stdout.strip()
            if txt.startswith("[["):
                res = json.loads(txt)
                break
            else:
                res = {"error": txt[:120]}
        except Exception as e:
            res = {"error": str(e)[:120]}
        time.sleep(4)
    out[h] = res
    if isinstance(res, list):
        stamps = [row[1] for row in res[1:]]
        print(f"{h}: {len(stamps)} captures, first {stamps[0] if stamps else '-'}, last {stamps[-1] if stamps else '-'}")
    else:
        print(f"{h}: FAILED {res}")
json.dump(out, open("c888_cdx_2026-12-18.json", "w"), indent=1)
print("saved c888_cdx_2026-12-18.json")
