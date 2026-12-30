#!/usr/bin/env python3
"""(808) SBS football-legend handles: Devaney / Rimington / Solich census.
Brush-field rows corpus-wide (sotd_2016..2026_full.json) + all-field hit counts
to separate genuine SBS brush rows from false positives.
Run 2026-12-29 ~17:06 CST."""
import json, re, glob, collections

FIELDS = ['razor','blade','brush','soap','preshave','aftershave','fragrance','bowl','other','notes']
rows = []
for path in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    rows.extend(json.load(open(path)))
print('corpus rows:', len(rows))
print('max thread_date:', max(r.get('thread_date') or '' for r in rows))

for name in ['devaney', 'rimington', 'solich']:
    pat = re.compile(name, re.I)
    brush_rows = [r for r in rows if r.get('brush') and pat.search(r['brush'])]
    print(f'\n=== {name.upper()}: brush-field rows = {len(brush_rows)} ===')
    for r in brush_rows:
        print(f"  {r.get('thread_date')} {r.get('author')} | brush={r.get('brush')!r} | notes={(r.get('notes') or '')[:120]!r}")
    # all-field counts
    per_field = collections.Counter()
    for r in rows:
        for f in FIELDS:
            v = r.get(f)
            if v and pat.search(str(v)):
                per_field[f] += 1
    print('  all-field hits:', dict(per_field))
    # authors of brush rows
    print('  brush authors:', collections.Counter(r.get('author') for r in brush_rows))
