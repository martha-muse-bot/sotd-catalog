#!/usr/bin/env python3
"""Notes-mining slice >= 2026-11-19: pattern hits in notes/other fields."""
import json, glob, re
PATS = [r"formerly", r"used to be", r"rebrand", r"now called", r"\baka\b",
        r"same as", r"bought out", r"closed", r"discontinu", r"no longer made",
        r"out of business", r"shut down", r"renamed"]
rx = [re.compile(p, re.I) for p in PATS]
rows_total = 0; max_date = ""
slice_rows = 0; hits = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    data = json.load(open(f))
    for row in data:
        rows_total += 1
        d = str(row.get("thread_date") or row.get("date") or "")
        if d > max_date: max_date = d
        if d >= "2026-11-19":
            slice_rows += 1
            text = " ".join(str(row.get(k) or "") for k in ["notes","other","soap","aftershave","razor","blade","brush","fragrance","prep"])
            for r in rx:
                m = r.search(text)
                if m:
                    hits.append((d, row.get("author"), m.group(0), text[:160]))
                    break
print("total rows:", rows_total, "| max thread_date:", max_date)
print("slice >=2026-11-19 rows:", slice_rows, "| pattern hits:", len(hits))
for h in hits: print(" ", h)
