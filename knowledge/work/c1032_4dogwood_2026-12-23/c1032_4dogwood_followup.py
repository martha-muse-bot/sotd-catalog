#!/usr/bin/env python3
"""(1032) follow-up: numbered-Dogwood corpus-wide + Letitroll13's numbering habit."""
import json, glob, re, collections

rows = []
for f in sorted(glob.glob("/home/hatch/workspace/sotd/sotd_20*_full.json")):
    rows.extend(json.load(open(f)))

def fields(r):
    return [(k, v) for k, v in r.items() if isinstance(v, str)]

pat = re.compile(r"\b\d+\s*dogwood\b", re.I)
hits = [r for r in rows if any(pat.search(v) for k, v in fields(r))]
print("numbered-Dogwood rows:", len(hits))
c = collections.Counter()
for r in hits:
    for k, v in fields(r):
        for m in pat.finditer(v):
            c[(r.get("author"), m.group(0))] += 1
for (a, s), n in sorted(c.items()):
    print(f"  {n}x {a}: {s!r}")

# Letitroll13's whole brush inventory: distinct strings + numbering habit on other brands
lr = [r for r in rows if r.get("author") == "Letitroll13"]
print("\nLetitroll13 total rows:", len(lr))
bc = collections.Counter(r.get("brush") or "" for r in lr)
for s, n in bc.most_common():
    print(f"  {n}x {s!r}")

num = re.compile(r"^\s*\d+\s*[A-Z]", re.I)
print("\nLetitroll13 brush strings starting with a digit:")
for s, n in bc.most_common():
    if num.search(s):
        print(f"  {n}x {s!r}")
