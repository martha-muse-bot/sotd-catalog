#!/usr/bin/env python3
"""c1061: anchovie7468 Omega Inverted Ash Handle cluster census.
Full corpus (sotd_2016-2026_full.json). Anchors on the brush field.
"""
import json, glob, re
from collections import Counter

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print('corpus rows:', len(rows))

def brush(r):
    return (r.get('brush') or '')

anch = [r for r in rows if (r.get('author') or '') == 'anchovie7468']
print('anchovie7468 rows total:', len(anch))
inv = [r for r in anch if 'invert' in brush(r).lower()]
print('anchovie7468 brush rows with invert:', len(inv))
c = Counter(brush(r) for r in inv)
for s, n in c.most_common():
    print(f'  {n:3d}  {s!r}')
print()
codes = [r for r in anch if re.search(r'\b(21713|17042|11047)\b', brush(r))]
print('anchovie7468 rows with 21713/17042/11047 in brush:', len(codes))
c2 = Counter(brush(r) for r in codes)
for s, n in c2.most_common():
    print(f'  {n:3d}  {s!r}')
print()
print('--- inverted rows with dates (first/last per string) ---')
from collections import defaultdict
by = defaultdict(list)
for r in inv:
    by[brush(r)].append(r.get('date') or r.get('thread_date') or '')
for s, ds in sorted(by.items()):
    ds2 = [d for d in ds if d]
    print(f'  {len(ds):3d}  {min(ds2) if ds2 else "?"} .. {max(ds2) if ds2 else "?"}  {s!r}')
print()
print('--- any author, brush contains 21713 ---')
c3 = Counter()
for r in rows:
    if '21713' in brush(r):
        c3[(r.get('author') or '', brush(r))] += 1
for (a, s), n in c3.most_common():
    print(f'  {n:3d}  {a}  {s!r}')
print()
print('--- any author, brush contains 17042 ---')
c4 = Counter()
for r in rows:
    if '17042' in brush(r):
        c4[(r.get('author') or '', brush(r))] += 1
for (a, s), n in c4.most_common():
    print(f'  {n:3d}  {a}  {s!r}')
print()
print('--- any author, brush contains invert (case-insens) ---')
c5 = Counter()
for r in rows:
    if 'invert' in brush(r).lower():
        c5[(r.get('author') or '', brush(r))] += 1
for (a, s), n in c5.most_common():
    print(f'  {n:3d}  {a}  {s!r}')
