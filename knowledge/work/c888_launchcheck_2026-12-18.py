#!/usr/bin/env python3
"""(888) follow-on: first genuine product-string dates for the 6 leftover batchguard flags."""
import json, glob, re
FILES = sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json"))
def norm(s):
    if isinstance(s, dict): s = json.dumps(s)
    elif not isinstance(s, str): s = str(s or "")
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
CASES = {
 "ramblin-man": (["ramblin man"], "2019-04-26"),
 "duchess": (["duchess"], "2020-06-12"),
 "duke": (["duke"], "2020-06-12"),
 "evie": (["evie"], "2020-02-07"),
 "queen-of-hearts": (["queen of hearts"], "2020-02-07"),
}
first = {k: None for k in CASES}
for f in FILES:
    for r in json.load(open(f)):
        d = r.get("thread_date") or ""
        for scent, (needles, batch) in CASES.items():
            for fld in ("soap","aftershave","fragrance","preshave"):
                for seg in (r.get(fld) or "").split("|"):
                    ns = norm(seg)
                    if any(n in ns for n in needles) and "stirling" in ns:
                        if first[scent] is None or d < first[scent][0]:
                            first[scent] = (d, r.get("author"), seg.strip()[:200])
for scent, (needles, batch) in CASES.items():
    print(f"{scent} (cluster {batch}): first Stirling product string {first[scent]}")
