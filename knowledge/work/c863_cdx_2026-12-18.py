#!/usr/bin/env python3
"""(863) CDX prefix first-capture for the 14 WEAK bare handles + Bonafide/
Oud Sigma/Carmichael old handles. Retries x3; IA flaps, so partial is fine."""
import json, subprocess, time

HANDLES = [
    "arance-mandarini-aftershave-splash", "banana-taffy-bath-soap",
    "ben-franklin-witch-hazel-aloe-1oz", "coconut-lime-aftershave-splash",
    "dunshire-aftershave-splash", "glacial-wintergreen-aftershave-splash",
    "hipster-aftershave-splash", "island-man-aftershave-splash",
    "lime-aftershave-splash", "outdoor-man-aftershave-splash",
    "outdoor-man-shave-soap", "saguaro-blossom-aftershave-splash",
    "sb-129-aftershave-splash", "scarn-aftershave-splash",
    # old handles of the re-created scents, for the (862) cross-check
    "bonafide-aftershave-splash-2oz", "bonafide-shave-soap-3oz",
    "oud-sigma-aftershave-splash-2oz",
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
json.dump(out, open("c863_cdx_2026-12-18.json", "w"), indent=1)
print("saved c863_cdx_2026-12-18.json")
