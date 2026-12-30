#!/usr/bin/env python3
"""(1020) Semogue B15 census: find every dataset row mentioning B15 near Semogue,
plus all bare 'B15' brush-field strings, to identify what product it is."""
import json, glob, re, collections

rows = []
for path in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    year = path.split('_')[-2]
    with open(path) as f:
        data = json.load(f)
    entries = data if isinstance(data, list) else data.get('entries', data)
    for e in entries:
        if not isinstance(e, dict):
            continue
        blob = json.dumps(e, ensure_ascii=False)
        if re.search(r'\bB15\b', blob, re.I):
            rows.append((year, e))

print(f"rows containing B15 (any field): {len(rows)}")
for year, e in rows:
    print('---', year, json.dumps(e, ensure_ascii=False)[:1200])

# Semogue brush-field census: distinct brush strings containing 'semogue'
sem = collections.Counter()
for path in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    with open(path) as f:
        data = json.load(f)
    entries = data if isinstance(data, list) else data.get('entries', data)
    for e in entries:
        if not isinstance(e, dict):
            continue
        b = e.get('brush') or ''
        if isinstance(b, str) and 'semogue' in b.lower():
            sem[b.strip()] += 1
print(f"\ndistinct Semogue brush strings: {len(sem)}")
for s, c in sorted(sem.items()):
    if re.search(r'\bB\d', s, re.I):
        print(f"  {c:4d}  {s}")
