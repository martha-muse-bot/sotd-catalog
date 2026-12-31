#!/usr/bin/env python3
"""Run 2026-12-29 ~23:06 — dataset census for (1270) Shaving Society + (471)/(479) TFS watches."""
import json, glob, re, collections
total = 0; maxd = ''
ss_rows = []; tfs80as = []; tfs75as = []; tfs80soap = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    d = json.load(open(f))
    rows = d if isinstance(d, list) else d.get('rows', [])
    total += len(rows)
    for r in rows:
        if r.get('thread_date','') > maxd: maxd = r.get('thread_date','')
        blob = json.dumps(r).lower()
        if 'shaving society' in blob or 'shavingsociety' in blob:
            ss_rows.append(r)
        asf = (r.get('aftershave') or '').lower()
        if 'tfs' in blob and '80' in blob and ('aftershave' in asf or '80' in asf):
            tfs80as.append(r)
        if '75th' in asf and 'tfs' in (asf + (r.get('soap') or '').lower() + blob):
            tfs75as.append(r)
print(f'TOTAL rows: {total}  max thread_date: {maxd}')
print(f'Shaving Society rows: {len(ss_rows)}')
auth = collections.Counter(r.get('author') for r in ss_rows)
print('  authors:', dict(auth))
brushes = collections.Counter((r.get('brush') or '')[:90] for r in ss_rows if r.get('brush'))
for b, c in brushes.most_common(30):
    print(f'  {c}x brush={b}')
notes_hits = [r for r in ss_rows if not r.get('brush') and 'shaving society' in (r.get('notes') or '').lower()]
print(f'  notes-only rows: {len(notes_hits)}')
for r in notes_hits:
    m = re.search(r'.{0,60}shaving societ.{0,60}', r.get('notes') or '', re.I)
    print('   ', r.get('thread_date'), r.get('author'), '|', (m.group(0).replace('\n',' / ') if m else ''))
print(f'TFS 80th aftershave-field rows: {len(tfs80as)}')
for r in tfs80as: print('  ', r.get('thread_date'), r.get('author'), '|', r.get('aftershave'))
print(f'TFS 75th aftershave-field rows: {len(tfs75as)}')
for r in tfs75as: print('  ', r.get('thread_date'), r.get('author'), '|', r.get('aftershave'))
json.dump({'total': total, 'maxd': maxd, 'ss_rows': len(ss_rows),
           'ss_brushes': dict(brushes)}, open('c1272_dataset.json','w'), indent=1)
