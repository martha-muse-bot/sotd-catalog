import json, glob, re, collections
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
rows = 0; mx = None
hits = collections.Counter()
genuine = []
for f in files:
    try: data = json.load(open(f))
    except Exception as e:
        print('ERR', f, e); continue
    items = data if isinstance(data, list) else data.get('entries', data)
    for r in items:
        rows += 1
        d = r.get('date') or r.get('created') or ''
        if d and (mx is None or d > mx): mx = d
        s = json.dumps(r, ensure_ascii=False)
        if re.search(r'barbos', s, re.I):
            for field in ['soap','aftershave','fragrance','razor','blade','brush','other','notes']:
                v = r.get(field)
                if isinstance(v, str) and re.search(r'barbos', v, re.I):
                    hits[(field, v.strip()[:80])] += 1
                    genuine.append((d, r.get('author'), field, v.strip()[:120]))
print('rows', rows, 'maxdate', mx)
print('--- barbos field hits ---')
for (f,v),c in sorted(hits.items()):
    print(f'{c:4d}  [{f}] {v}')
print('--- genuine rows detail ---')
for g in sorted(genuine):
    print(g)
