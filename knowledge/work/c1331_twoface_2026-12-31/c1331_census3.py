#!/usr/bin/env python3
"""Precise per-field TWOFACE census: split on '|', keep product segments only."""
import json, glob, collections, re

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_*.json")):
    d = json.load(open(f))
    rows.extend(d if isinstance(d, list) else d.get("rows", d.get("data", [])))

def norm(s): return s.lower().replace(" ", "").replace("-", "")

counts = collections.Counter()
strings = collections.Counter()
authors = collections.defaultdict(set)
dates = []
for r in rows:
    for k in ["brush", "soap", "aftershave"]:
        v = r.get(k)
        if not isinstance(v, str):
            continue
        for seg in v.split("|"):
            s = seg.strip()
            if "twoface" not in norm(s):
                continue
            if "frank" in s.lower():
                continue
            if re.search(r"two face (passes|of )", s, re.I):
                continue
            counts[k] += 1
            strings[(k, re.sub(r"\[.*?\]\(.*?\)", "", s).strip()[:110])] += 1
            authors[(k, re.sub(r"\[.*?\]\(.*?\)", "", s).strip()[:110])].add(r.get("author", "?"))
            dates.append(str(r.get("thread_date", ""))[:10])
print("genuine per-field TWOFACE hits:", dict(counts), "total:", sum(counts.values()))
for (k, s), c in strings.most_common(40):
    print(f"  {c}x [{k}] {s}  authors={sorted(authors[(k,s)])}")
print("date range:", min(dates), "->", max(dates))
