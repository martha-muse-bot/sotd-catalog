#!/usr/bin/env python3
"""(c4-narrow-389) Stirling balm/oil CDX recheck, 2026-12-19 ~05:06 run.
Window Jul 8 -> Dec 19, 2026 for Executive Man + Sandalwood oil/balm handles;
all-time controls for the Executive Man pair. Last check 2026-12-18 was
INCONCLUSIVE (all 12 CDX calls 000'd, IA unreachable)."""
import json, subprocess, sys, os
W = "/home/hatch/workspace/sotd/knowledge/work/c389_recheck_2026-12-19/"
os.makedirs(W, exist_ok=True)

def cdx(url, extra=""):
    q = f"http://web.archive.org/cdx/search/cdx?url={url}&output=json&collapse=digest&filter=statuscode:200{extra}"
    out = subprocess.run(["curl", "-s", "--max-time", "90", "--retry", "2", q],
                         capture_output=True, text=True)
    try:
        return json.loads(out.stdout)
    except Exception:
        print("CDX FAILED:", url, repr(out.stdout[:200]), file=sys.stderr)
        return None

HANDLES = [
 "executive-man-beard-pre-shave-oil",
 "executive-man-post-shave-balm",
 "sandalwood-beard-pre-shave-oil",
 "sandalwood-post-shave-balm",
]
res = {}
for h in HANDLES:
    u = f"stirlingsoap.com/products/{h}"
    res[h+"_window"] = cdx(u, "&from=20260708&to=20261219")
    json.dump(res[h+"_window"], open(W+f"c389_{h}_window.json","w"), indent=1)
for h in HANDLES[:2]:
    u = f"stirlingsoap.com/products/{h}"
    res[h+"_all"] = cdx(u)
    json.dump(res[h+"_all"], open(W+f"c389_{h}_all.json","w"), indent=1)

def summary(key):
    d = res[key]
    if d is None: return f"{key}: CDX FAILED"
    rows = d[1:]
    latest = max((r[1] for r in rows), default="none")
    return f"{key}: {len(rows)} captures, latest {latest}"
for k in sorted(res): print(summary(k))
print("wrote", W)
