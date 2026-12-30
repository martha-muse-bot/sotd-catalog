import json, glob, re, collections
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
c = collections.Counter(); rows=[]
for f in files:
    data = json.load(open(f))
    for r in data:
        b = r.get('brush') or ''
        if b and 'brown' in b.lower() and 'synthetic' in b.lower():
            c[r.get('author')] += 1
            rows.append((r.get('thread_date'), r.get('author'), b))
print('brown synthetic brush rows:', len(rows), 'authors:', dict(c))
for d,a,b in sorted(rows)[:25]:
    print(d,a,'|',b)
