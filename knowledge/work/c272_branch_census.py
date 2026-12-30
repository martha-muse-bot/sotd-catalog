#!/usr/bin/env python3
"""Census Leaf Branch strings across sotd_2016-2026_full.json + what they route to."""
import json, glob, re
from collections import Counter
FIELDS = ["soap","aftershave","blade","razor","brush","fragrance","prep","other"]
rx = re.compile(r"\bbranch\b", re.I)
rows_total = 0; max_date = ""
hits = 0; row_ids = set(); authors = set(); years = set(); last = ""
strings = Counter(); fields = Counter()
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    data = json.load(open(f))
    for row in data:
        rows_total += 1
        d = str(row.get("thread_date") or row.get("date") or "")
        if d > max_date: max_date = d
        for fld in FIELDS:
            v = row.get(fld)
            if isinstance(v, str) and rx.search(v):
                hits += 1; row_ids.add(row.get("id") or id(row))
                authors.add(row.get("author") or row.get("user") or "?")
                years.add(d[:4]); last = max(last, d)
                fields[fld] += 1; strings[v.strip()[:100]] += 1
print("total rows:", rows_total, "| max thread_date:", max_date)
print(f"Branch: field_hits={hits} distinct_rows={len(row_ids)} authors={len(authors)} years={sorted(years)} last={last}")
print("by field:", dict(fields))
print("top strings:")
for s, c in strings.most_common(20): print(f"  {c}x {s!r}")
