import json, glob, re
from collections import Counter, defaultdict

files = sorted(glob.glob('sotd_20*_full.json'))
rows = []
for f in files:
    with open(f) as fh:
        data = json.load(fh)
    for r in data:
        rows.append(r)
print("total rows:", len(rows))
print("keys sample:", list(rows[0].keys()))

# find "black mag" anywhere (case-insensitive)
pat = re.compile(r'black\s*mag', re.I)
hits = [r for r in rows if any(isinstance(v, str) and pat.search(v) for v in r.values())]
print("black-mag rows (any field):", len(hits))
authors = Counter(r.get('author') for r in hits)
print("authors:", authors.most_common(10))
# which fields
fieldhits = Counter()
for r in hits:
    for k, v in r.items():
        if isinstance(v, str) and pat.search(v):
            fieldhits[k] += 1
print("fields:", fieldhits)
# distinct strings in brush field
brush = Counter()
for r in hits:
    for k in ('brush','Brush'):
        if isinstance(r.get(k), str) and pat.search(r[k]):
            brush[r[k]] += 1
print("distinct brush strings:", len(brush))
for s, c in brush.most_common(40):
    print(f"  {c}x  {s!r}")
