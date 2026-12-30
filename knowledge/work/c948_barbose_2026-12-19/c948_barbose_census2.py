import json, glob, re, collections
from datetime import datetime, timezone
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
rows = 0; mx = None
pat = re.compile(r'mattino|pomeriggio|\bsera\b', re.I)
hits = []
for f in files:
    data = json.load(open(f))
    items = data if isinstance(data, list) else data.get('entries', data)
    for r in items:
        rows += 1
        d = r.get('thread_date') or ''
        if d and (mx is None or d > mx): mx = d
        for field in ['soap','aftershave','fragrance','razor','blade','brush','other','notes']:
            v = r.get(field)
            if isinstance(v, str) and v != 'None' and pat.search(v):
                hits.append((d, r.get('author'), field, v.strip()[:140].replace('\n',' | ')))
print('rows', rows, 'max thread_date', mx, 'hits', len(hits))
for h in sorted(hits):
    print(h)
