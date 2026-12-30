#!/usr/bin/env python3
"""Census Dammusi / Smash / Uitwaaien (HoM) across sotd_2016-2026_full.json.
Field-level hits + distinct rows + authors + year spread + last use."""
import json, glob, re
from collections import Counter, defaultdict

FIELDS = ["soap","aftershave","blade","razor","brush","fragrance","prep","other"]
STATS = {t: {"field_hits":0,"rows":set(),"authors":set(),"years":set(),"last":"","field_counts":Counter(),"strings":Counter()} for t in ["dammusi","smash","uitwaaien"]}
targets = {"dammusi": re.compile(r"dammusi", re.I),
           "smash": re.compile(r"\bsmash\b", re.I),
           "uitwaaien": re.compile(r"uitwaaien", re.I)}
rows_total = 0
max_date = ""
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    data = json.load(open(f))
    for row in data:
        rows_total += 1
        d = str(row.get("thread_date") or row.get("date") or "")
        if d > max_date: max_date = d
        for t, rx in targets.items():
            hits = []
            for fld in FIELDS:
                v = row.get(fld)
                if isinstance(v, str) and rx.search(v):
                    hits.append((fld, v))
            if hits:
                S = STATS[t]
                S["field_hits"] += len(hits)
                S["rows"].add(row.get("id") or id(row))
                S["authors"].add(row.get("author") or row.get("user") or "?")
                S["years"].add(d[:4])
                S["last"] = max(S["last"], d)
                for fld, v in hits:
                    S["field_counts"][fld] += 1
                    S["strings"][v.strip()[:80]] += 1
print("total rows:", rows_total, "| max thread_date:", max_date)
for t, s in STATS.items():
    print(f"\n== {t} == field_hits={s['field_hits']} distinct_rows={len(s['rows'])} authors={len(s['authors'])} years={sorted(s['years'])} last={s['last']}")
    print("  by field:", dict(s["field_counts"]))
    print("  top strings:", s["strings"].most_common(12))
