import json, glob, re, collections
pat = re.compile(r'american vintage', re.I)
rows = []
for f in sorted(glob.glob('sotd_*_full.json')) + sorted(glob.glob('matched_*.json')):
    try:
        with open(f) as fh:
            data = json.load(fh)
    except Exception as e:
        print("ERR", f, e); continue
    entries = data if isinstance(data, list) else data.get('entries', data.get('posts', []))
    for e in entries:
        hits = []
        def walk(o, path=''):
            if isinstance(o, str):
                if pat.search(o):
                    hits.append((path, o))
            elif isinstance(o, dict):
                for k, v in o.items():
                    walk(v, path + '/' + str(k))
            elif isinstance(o, list):
                for i, v in enumerate(o):
                    walk(v, path + f'[{i}]')
        walk(e)
        if hits:
            rows.append((f, e.get('thread_date') or e.get('date') or '', e.get('author') or e.get('user') or '', hits))
print(f"TOTAL rows containing 'american vintage' (any field, sotd+matched): {len(rows)}")
for f, d, a, hits in rows:
    print(f"--- {f} {d} u/{a}")
    for p, s in hits:
        print(f"    [{p}] {s!r}")
