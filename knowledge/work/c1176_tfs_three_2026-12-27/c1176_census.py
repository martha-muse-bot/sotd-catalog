import json, glob, re, os

rows = []
for fn in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    with open(fn) as f:
        data = json.load(f)
    for r in data:
        rows.append(r)
print('total rows', len(rows))

def show(pat, label):
    hits = []
    rx = re.compile(pat, re.I)
    for r in rows:
        for field in ('soap', 'aftershave', 'razor', 'brush', 'blade', 'fragrance', 'other'):
            v = r.get(field) or ''
            if isinstance(v, dict):
                v = json.dumps(v)
            if rx.search(v):
                hits.append((r.get('date'), r.get('author'), field, v, (r.get('notes') or '')[:200]))
    print(f'--- {label}: {len(hits)} rows ---')
    for h in hits:
        print(h)

show(r'mattino', 'mattino (any field)')
show(r'forti sensazioni', 'forti sensazioni (any field)')
show(r'75th|75°|75 annivers', '75th / 75-degree / 75 anniversario (any field)')
show(r'\bTSF\b', 'TSF (any field)')
