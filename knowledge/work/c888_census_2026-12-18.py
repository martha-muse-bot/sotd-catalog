#!/usr/bin/env python3
"""(888) dataset census: first uses of the 9 flagged scents / formats vs batch dates."""
import json, glob, re
from collections import defaultdict

FILES = sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json"))
FIELDS = ["soap","aftershave","fragrance","preshave","razor","blade","brush","other","notes"]

def norm(s):
    if isinstance(s, dict): s = json.dumps(s)
    elif not isinstance(s, str): s = str(s or "")
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

# scent -> (needles, batch_date, format_field_hint)
CASES = {
 "campania":      (["campania"], "2021-04-27", "launch check: any string before Apr 2021?"),
 "candy-cane":    (["candy cane"], "2021-10-31", "launch check: any string before Oct 2021?"),
 "evergreen-forest": (["evergreen forest"], "2021-12-08", "launch check: any string before Dec 2021?"),
 "deep-blue-sea": (["deep blue sea"], "2020-09-04", "balm-format check: balm strings before Sep 2020?"),
 "margaritas-in-the-arctic": (["margaritas in the arctic","margaritas"], "2020-09-04", "balm-format check"),
 "sandpiper":     (["sandpiper"], "2020-09-04", "balm-format check"),
 "christmas-eve": (["christmas eve"], "2023-11-01", "balm-format check: balm strings before Nov 2023?"),
 "oro-valley":    (["oro valley"], "2023-11-08", "balm-format check"),
 "sandalwood":    (["sandalwood"], "2023-11-08", "balm-format check (Stirling sandalwood only)"),
}
first_any = {k: None for k in CASES}
first_balm = {k: None for k in CASES}
first_splash = {k: None for k in CASES}
first_edt = {k: None for k in CASES}
per_year = {k: defaultdict(int) for k in CASES}
examples = {k: {} for k in CASES}
total = 0
for f in FILES:
    rows = json.load(open(f))
    total += len(rows)
    for r in rows:
        d = r.get("thread_date") or ""
        for scent, (needles, batch, _note) in CASES.items():
            hit_fields = []
            for fld in FIELDS:
                v = r.get(fld) or ""
                nv = norm(v)
                if any(n in nv for n in needles):
                    hit_fields.append(fld)
            if not hit_fields: continue
            per_year[scent][d[:4]] += 1
            if first_any[scent] is None or d < first_any[scent][0]:
                first_any[scent] = (d, r.get("author"), hit_fields, (r.get("aftershave") or r.get("soap") or "")[:160])
            # balm: aftershave field containing scent + 'balm'
            af = norm(r.get("aftershave") or "")
            if any(n in af for n in needles) and "balm" in af:
                if first_balm[scent] is None or d < first_balm[scent][0]:
                    first_balm[scent] = (d, r.get("author"), (r.get("aftershave") or "")[:200])
            if any(n in af for n in needles) and ("splash" in af or "aftershave" in af):
                if first_splash[scent] is None or d < first_splash[scent][0]:
                    first_splash[scent] = (d, r.get("author"), (r.get("aftershave") or "")[:200])
            fr = norm(r.get("fragrance") or "")
            if any(n in fr for n in needles):
                if first_edt[scent] is None or d < first_edt[scent][0]:
                    first_edt[scent] = (d, r.get("author"), (r.get("fragrance") or "")[:200])
print(f"corpus rows scanned: {total}")
for scent, (needles, batch, note) in CASES.items():
    print(f"\n===== {scent} (batch {batch}; {note})")
    print(f"  first ANY:    {first_any[scent]}")
    print(f"  first BALM:   {first_balm[scent]}")
    print(f"  first SPLASH: {first_splash[scent]}")
    print(f"  first EDT:    {first_edt[scent]}")
    print(f"  per-year rows: {dict(sorted(per_year[scent].items()))}")
