import json, glob, re

rows = []
for fn in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    with open(fn) as f:
        data = json.load(f)
    for r in data:
        rows.append(r)
print('total rows', len(rows))

def show(pat, label, fields=('soap','aftershave','razor','brush','blade','fragrance','other')):
    hits = []
    rx = re.compile(pat, re.I)
    for r in rows:
        for field in fields:
            v = r.get(field) or ''
            if isinstance(v, dict):
                v = json.dumps(v)
            if rx.search(v):
                hits.append((r.get('date'), r.get('author'), field, v, (r.get('notes') or '')[:200]))
    print(f'--- {label}: {len(hits)} rows ---')
    for h in hits:
        print(h)

show(r'forti sensazioni', 'forti sensazioni (any field)')
show(r'5\.11', '5.11 (any field)')
show(r'pomeriggio', 'pomeriggio (any field)')
show(r'\bsera\b', 'sera (any field)')
show(r'75th|75°|75 annivers', '75th (any field)')
show(r'tcheon|tfs', 'tfs/tcheon (aftershave field only)', fields=('aftershave',))
