import json, glob, re
from collections import Counter
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows += json.load(open(f))
print('corpus rows:', len(rows), '| max date:', max(r.get('thread_date','') for r in rows))
# soap-field Kryptonite strings
soap_hits = [r for r in rows if 'kryptonite' in (r.get('soap') or '').lower()]
print('soap-field kryptonite rows:', len(soap_hits))
v2 = [r for r in soap_hits if re.search(r'\b(v2|kryptonite 2|kryptonite-2|k2)\b', (r.get('soap') or ''), re.I)]
print('v2-tagged soap rows:', len(v2), '| authors:', len(set(r.get('author') for r in v2)))
print('v2 authors:', Counter(r.get('author') for r in v2))
print('v2 date range:', min(r.get('thread_date','') for r in v2), '->', max(r.get('thread_date','') for r in v2))
print('distinct v2 soap strings:')
for s, c in Counter(r.get('soap') for r in v2).most_common(20):
    print('  ', c, '|', s)
tusk = [r for r in soap_hits if 'tusk' in (r.get('soap') or '').lower()]
print('tusk-variant soap rows:', len(tusk))
for r in tusk[:6]:
    print('  ', r.get('thread_date'), r.get('author'), '|', r.get('soap'))
# aftershave + fragrance v2 rows
as_hits = [r for r in rows if re.search(r'kryptonite', (r.get('aftershave') or ''), re.I)]
as_v2 = [r for r in as_hits if re.search(r'\bv2\b|kryptonite 2', (r.get('aftershave') or ''), re.I)]
print('aftershave-field kryptonite rows:', len(as_hits), '| v2-tagged:', len(as_v2), '| authors:', len(set(r.get('author') for r in as_v2)))
fr_hits = [r for r in rows if re.search(r'kryptonite', (r.get('fragrance') or ''), re.I)]
fr_v2 = [r for r in fr_hits if re.search(r'\bv2\b|kryptonite 2|\(2025\)', (r.get('fragrance') or ''), re.I)]
print('fragrance-field kryptonite rows:', len(fr_hits), '| v2-tagged:', len(fr_v2), '| authors:', len(set(r.get('author') for r in fr_v2)))
