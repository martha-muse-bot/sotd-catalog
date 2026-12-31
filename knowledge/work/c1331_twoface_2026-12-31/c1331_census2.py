#!/usr/bin/env python3
"""Genuine TWOFACE product rows only (exclude Frank Shaving 'Two Face', prose, Gillette nickname)."""
import json, glob, collections

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_*.json")):
    d = json.load(open(f))
    items = d if isinstance(d, list) else d.get("rows", d.get("data", []))
    rows.extend(items)

FIELDS = ["brush", "soap", "aftershave", "razor"]
genuine = []
for r in rows:
    for k in FIELDS:
        v = r.get(k)
        if isinstance(v, str) and "twoface" in v.lower().replace(" ", "").replace("-", ""):
            if "frank" in v.lower():
                continue
            genuine.append((r.get("thread_date", "")[:10], r.get("author", "?"), k, v.strip()))
            break
print("genuine TWOFACE product rows:", len(genuine))
for d, a, k, v in sorted(genuine):
    print(f"  {d} {a:16s} [{k}] {v[:110]}")
print()
print("by field:", dict(collections.Counter(k for _, _, k, _ in genuine)))
print("by author:", dict(collections.Counter(a for _, a, _, _ in genuine)))
# pridetwo brush rows: dates
print("brush rows:")
for d, a, k, v in sorted(genuine):
    if k == "brush":
        print(f"  {d} {a}: {v[:100]}")
