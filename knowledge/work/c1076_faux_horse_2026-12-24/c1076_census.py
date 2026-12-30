import json, glob, re, collections

files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
pat = re.compile(r'faux[\s\-]?horse', re.I)
rows = []
for f in files:
    with open(f) as fh:
        data = json.load(fh)
    for r in data:
        # r is a dict; fields vary; search all string values
        blob = json.dumps(r)
        if pat.search(blob):
            rows.append((f.split('/')[-1], r))

print("total rows with faux[- ]horse:", len(rows))
authors = collections.Counter()
for f, r in rows:
    authors[r.get('author','?')] += 1
print("authors:", dict(authors))
for f, r in rows:
    print('---', f, r.get('thread_date') or r.get('date'), '|', r.get('author'))
    for k, v in r.items():
        if isinstance(v, str) and pat.search(v):
            print('   ', k, '=', v)
        elif isinstance(v, list):
            for item in v:
                if isinstance(item, str) and pat.search(item):
                    print('   ', k, '=', item)
