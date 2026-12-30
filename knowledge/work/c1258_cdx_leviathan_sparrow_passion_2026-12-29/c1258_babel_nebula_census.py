#!/usr/bin/env python3
"""(1227) Babel Nebula attestation discrepancy — brush-field census vs the
unverified cluster's attestation (uses 2, 1 author, years [2024])."""
import json, glob, collections
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    d = json.load(open(f))
    rows.extend(d if isinstance(d, list) else [])
babel = [r for r in rows if 'babel' in (r.get('brush') or '').lower()]
print('total corpus rows:', len(rows))
print('brush-field "babel" rows:', len(babel))
print('authors:', dict(collections.Counter(r['author'] for r in babel)))
print('years:', dict(collections.Counter(r['thread_date'][:4] for r in babel)))
print('distinct brush strings:', dict(collections.Counter(r['brush'] for r in babel)))
print('thread_ids of the 2 attestation examples present:',
      '18zu2e8' in [r['thread_id'] for r in babel], '193vlfi' in [r['thread_id'] for r in babel])
print('2024 rows:')
for r in babel:
    if r['thread_date'].startswith('2024'):
        print('  ', r['thread_date'], r['thread_id'], r['author'], '|', r['brush'])
print('first/last 2023 rows:')
ys = sorted(babel, key=lambda r: r['thread_date'])
for r in ys[:2] + ys[-3:]:
    print('  ', r['thread_date'], r['thread_id'], r['author'])
# notes-only mentions (brush field is something else)
notes_only = [r for r in rows if 'babel nebula' in (r.get('notes') or '').lower()
              and 'babel' not in (r.get('brush') or '').lower()]
print('notes-only "Babel Nebula" rows:', len(notes_only))
for r in notes_only:
    print('  ', r['thread_date'], r['thread_id'], r['author'], '| brush field:', r.get('brush'))
json.dump({'n_brush': len(babel), 'n_notes_only': len(notes_only),
           'dates': sorted(r['thread_date'] for r in babel)},
          open('c1258_babel_nebula_rows.json','w'), indent=1)
