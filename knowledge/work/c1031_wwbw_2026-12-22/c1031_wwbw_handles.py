#!/usr/bin/env python3
"""(1031) WWBW handle-name census: quoted names in genuine brush strings + 2025/26 rows."""
import json, glob, re
from collections import Counter, defaultdict
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_2016_full.json')) + \
         sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    data = json.load(open(f))
    if isinstance(data, dict):
        data = data.get('entries') or data.get('rows') or []
    for r in data:
        b = r.get('brush') or ''
        if re.search(r'wwbw|wild west brushworks?', b, re.I) and len(b) < 300 and 'Post:' not in b:
            rows.append(r)
print(f"genuine brush rows: {len(rows)}; authors: {len(set(r['author'] for r in rows))}")
names = defaultdict(set)   # name -> authors
name_rows = Counter()
for r in rows:
    b = r['brush']
    for m in re.finditer(r'[“"]([^”"]{2,40})[”"]', b):
        nm = m.group(1).strip()
        names[nm].add(r['author'])
        name_rows[nm] += 1
print(f"\nquoted handle names: {len(names)}")
for nm in sorted(names, key=lambda n: -name_rows[n]):
    print(f"  {nm!r}: {name_rows[nm]} rows / {len(names[nm])} authors")
# unquoted handle tokens after 'Wild West Brushworks' / 'WWBW'
print("\n2025-2026 rows (author, date, brush):")
for r in sorted(rows, key=lambda r: r['thread_date']):
    if (r.get('thread_date') or '')[:4] in ('2025','2026'):
        print(f"  {r['author']} {r['thread_date']}: {r['brush']!r}")
