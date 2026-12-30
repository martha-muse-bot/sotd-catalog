#!/usr/bin/env python3
"""(c4-narrow-389) Stirling Executive Man balm/oil CDX recheck, suffix ff, 2026-11-26 ~19:06 run.
Replicates the fe recheck: all-time CDX (collapse=digest) for the balm and oil
product pages, a Jul 8 -> Nov 26 2026 window query, and a 2025 control window.
Writes c389_recheck_2026-11-26_ff.json next to this script.
"""
import json, subprocess, sys

W = "/home/hatch/workspace/sotd/knowledge/work/"

def cdx(url, extra=""):
    q = f"https://web.archive.org/cdx/search/cdx?url={url}&output=json&collapse=digest&filter=statuscode:200{extra}"
    out = subprocess.run(["curl", "-s", "--max-time", "60", "--retry", "2", q],
                         capture_output=True, text=True)
    try:
        return json.loads(out.stdout)
    except Exception:
        print("CDX FAILED:", url, out.stdout[:200], file=sys.stderr)
        return None

BALM = "stirlingsoap.com/products/executive-man-post-shave-balm"
OIL = "stirlingsoap.com/products/executive-man-beard-pre-shave-oil"

res = {}
res["balm_all"] = cdx(BALM)
res["oil_all"] = cdx(OIL)
res["balm_window"] = cdx(BALM, "&from=20260708&to=20261126")
res["oil_window"] = cdx(OIL, "&from=20260708&to=20261126")
res["balm_control"] = cdx(BALM, "&from=20250101&to=20251231")
res["oil_control"] = cdx(OIL, "&from=20250101&to=20251231")

def summary(key):
    d = res[key]
    if d is None:
        return f"{key}: CDX FAILED"
    rows = d[1:]
    latest = max((r[1] for r in rows), default="none")
    return f"{key}: {len(rows)} captures, latest {latest}"

for k in ["balm_all", "oil_all", "balm_window", "oil_window", "balm_control", "oil_control"]:
    print(summary(k))

json.dump(res, open(W + "c389_recheck_2026-11-26_ff.json", "w"), indent=1)
print("wrote c389_recheck_2026-11-26_ff.json")
