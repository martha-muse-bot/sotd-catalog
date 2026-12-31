#!/usr/bin/env python3
"""Dataset census: every 'twoface' string in sotd_*.json (all fields) + matched_*.json."""
import json, glob, collections, re

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_*.json")):
    try:
        d = json.load(open(f))
    except Exception as e:
        print("skip", f, e); continue
    items = d if isinstance(d, list) else d.get("rows", d.get("data", []))
    for r in items:
        rows.append(r)
print("sotd rows:", len(rows))

FIELDS = ["razor", "blade", "brush", "soap", "aftershave", "fragrance", "notes", "other",
          "pre_shave", "post_shave", "bowl", "scuttle", "author", "username"]
hits = []
for r in rows:
    blob = " ".join(str(r.get(k, "")) for k in FIELDS if isinstance(r.get(k), str))
    if "twoface" in blob.lower() or "two face" in blob.lower() or "two-face" in blob.lower():
        hits.append(r)
print("twoface rows:", len(hits))
byfield = collections.Counter()
authors = collections.Counter()
dates = []
strings = collections.Counter()
for r in hits:
    for k in FIELDS:
        v = r.get(k)
        if isinstance(v, str) and ("twoface" in v.lower() or "two face" in v.lower()):
            byfield[k] += 1
            strings[(k, v.strip()[:120])] += 1
    a = r.get("author") or r.get("username") or "?"
    authors[a] += 1
    d = r.get("thread_date") or r.get("date") or ""
    dates.append(str(d)[:10])
print("by field:", dict(byfield))
print("authors:", dict(authors))
print("date range:", min(dates) if dates else None, "->", max(dates) if dates else None)
print("distinct strings:")
for (k, s), c in strings.most_common(40):
    print(f"  {c}x [{k}] {s}")
print()
print("sample rows (first 12):")
for r in hits[:12]:
    print(" ", {k: r.get(k) for k in ["thread_date", "author", "brush", "soap", "aftershave", "notes"] if r.get(k)})
