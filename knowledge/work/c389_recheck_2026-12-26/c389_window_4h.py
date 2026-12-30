#!/usr/bin/env python3
"""(c4-narrow-389) Stirling balm/oil CDX recheck, 2026-12-26 ~09:06 run.
Window Jul 8 -> Dec 26, 2026 for Executive Man + Sandalwood oil/balm handles;
all-time controls already fetched this run (cdx_balm/oil_20261226.json)."""
import json, subprocess, os
W = "/home/hatch/workspace/sotd/knowledge/work/c389_recheck_2026-12-26/"
def cdx(url, extra=""):
    q = f"http://web.archive.org/cdx/search/cdx?url={url}&output=json&collapse=digest&filter=statuscode:200{extra}"
    out = subprocess.run(["curl", "-s", "--max-time", "90", "--retry", "2", q],
                         capture_output=True, text=True)
    try:
        return json.loads(out.stdout)
    except Exception:
        print("CDX FAILED:", url, repr(out.stdout[:200]))
        return None
HANDLES = [
 "executive-man-beard-pre-shave-oil",
 "executive-man-post-shave-balm",
 "sandalwood-beard-pre-shave-oil",
 "sandalwood-post-shave-balm",
]
for h in HANDLES:
    u = f"stirlingsoap.com/products/{h}"
    d = cdx(u, "&from=20260708&to=20261226")
    json.dump(d, open(W+f"c389_{h}_window_20261226.json","w"), indent=1)
    rows = d[1:] if d else None
    print(h, "window rows:", len(rows) if rows is not None else "FAILED", rows if rows else "")
print("wrote", W)
