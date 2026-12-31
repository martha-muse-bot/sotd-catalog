import json, glob, re, collections
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
brush_rows = []
other_rows = []
for f in files:
    with open(f) as fh:
        data = json.load(fh)
    rows = data if isinstance(data, list) else data.get('rows', data)
    for r in rows:
        b = (r.get('brush') or '')
        if re.search(r'\barno\b', b, re.I):
            brush_rows.append((f.split('/')[-1], r))
        else:
            s = json.dumps(r)
            if re.search(r'\barno\b', s, re.I):
                other_rows.append((f.split('/')[-1], r))
print("BRUSH-FIELD 'Arno' rows:", len(brush_rows))
auth = collections.Counter(r.get('author') for _, r in brush_rows)
print("authors:", dict(auth))
years = collections.Counter(r.get('thread_date','')[:4] for _, r in brush_rows)
print("years:", dict(sorted(years.items())))
strings = collections.Counter((r.get('brush') or '').strip() for _, r in brush_rows)
for s, c in strings.most_common(40):
    print(c, '|', s)
print()
print("OTHER-FIELD 'Arno' rows:", len(other_rows))
for f, r in other_rows[:20]:
    print(f, r.get('author'), r.get('thread_date'), {k: v for k, v in r.items() if v and 'arno' in str(v).lower()})
