import json, glob, re, collections
pat = re.compile(r'meridian', re.I)
rows = []
for f in sorted(glob.glob('sotd_*_full.json')):
    with open(f) as fh:
        data = json.load(fh)
    entries = data if isinstance(data, list) else data.get('entries', data.get('posts', []))
    for e in entries:
        # search all string fields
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
print(f"TOTAL rows containing 'meridian' (any field): {len(rows)}")
by_author = collections.Counter(r[2] for r in rows)
print("by author:", dict(by_author))
for f, d, a, hits in rows:
    print(f"--- {f} {d} u/{a}")
    for p, s in hits:
        print(f"    [{p}] {s!r}")
