#!/usr/bin/env python3
"""(1212) Sparrow S-1 standalone knot-entry check.

Census every 'sparrow' string in the full SOTD corpus (sotd_2016-2026_full.json,
242,991 rows, max 2026-12-20) and classify:
  A. standalone-knot strings (bare "Sparrow S-1"/"Sparrow S1"/"Sparrow knot",
     Oumo Sparrow knot without a handle name)
  B. handle+knot combos (Chisel & Hound Geaux, Oumo Babel Nebula, Grizzly Bay)
  C. Oumo "Sparrow" HANDLE model strings (handle/knot collision)
  D. other sparrows (non-Oumo brands, soap scents, notes-only, false positives)
Also: 'sparrow' in every field, author counts, first/last dates.
"""
import json, glob, re
from collections import Counter, defaultdict

FILES = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
FIELDS = ['razor', 'blade', 'brush', 'soap', 'preshave', 'aftershave', 'fragrance', 'bowl', 'other', 'notes']

rows = []
for f in FILES:
    for r in json.load(open(f)):
        rows.append(r)
print('total rows:', len(rows))

hits = []  # (year, field, author, thread_date, value, row)
for r in rows:
    for fld in FIELDS:
        v = r.get(fld)
        if isinstance(v, dict):
            v = json.dumps(v)
        if v and 'sparrow' in str(v).lower():
            hits.append((r.get('thread_date', '')[:4], fld, r.get('author'), r.get('thread_date'), v, r))

print('sparrow hits (field-level):', len(hits))
print(Counter((h[0], h[1]) for h in hits))

# --- brush-field census, the load-bearing table ---
brush = [h for h in hits if h[1] == 'brush']
print('\nbrush-field rows:', len(brush))
bystr = Counter(h[4] for h in brush)
for s, c in bystr.most_common():
    authors = sorted({h[2] for h in brush if h[4] == s})
    print(f'  {c:3d}x  {s!r}  authors={len(authors)} {authors[:6]}')

# classification of brush strings
def classify(s):
    sl = s.lower()
    if 'chisel' in sl or 'geaux' in sl:
        return 'B combo C&H Geaux'
    if 'babel' in sl or 'nebula' in sl:
        return 'B combo Oumo Babel Nebula'
    if 'grizzly' in sl:
        return 'B combo Grizzly Bay'
    if re.search(r'sparrow\s*s[- ]?1', sl):
        return 'A standalone S-1 knot'
    if 'sparrow' in sl and 'knot' in sl:
        return 'A standalone Sparrow knot (no S-1)'
    if 'sparrow' in sl and ('handle' in sl or 'oumo' in sl):
        return 'C? Sparrow handle/knot ambiguous'
    return 'D other'

print('\nbrush classification:')
cls = Counter(classify(h[4]) for h in brush)
for k, v in cls.most_common():
    print(f'  {k}: {v}')
for k in sorted(set(classify(h[4]) for h in brush)):
    sub = [h for h in brush if classify(h[4]) == k]
    print(f'\n--- {k} ({len(sub)} rows) ---')
    for h in sorted(sub, key=lambda x: x[3] or ''):
        print(f'  {h[3]} {h[2]} :: {h[4]!r}')

# --- all-field, non-brush ---
print('\nnon-brush field hits:')
for h in sorted([h for h in hits if h[1] != 'brush'], key=lambda x: (x[1], x[3] or '')):
    print(f'  {h[1]:10s} {h[3]} {h[2]} :: {h[4][:160]!r}')

json.dump([{'year': h[0], 'field': h[1], 'author': h[2], 'date': h[3], 'value': h[4]} for h in hits],
          open('c1212_sparrow_rows.json', 'w'), indent=1)
print('\nwrote c1212_sparrow_rows.json')
