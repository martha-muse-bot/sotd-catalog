import json, glob, re, collections
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows += json.load(open(f))
print('rows:', len(rows), 'max:', max(r.get('thread_date','') for r in rows))
pat=re.compile(r'\b1776\b')
hits=[r for r in rows if any(isinstance(v,str) and pat.search(v) for v in r.values())]
print('any-field "1776" rows:', len(hits))
by=collections.Counter()
for r in hits:
    for k,v in r.items():
        if isinstance(v,str) and pat.search(v):
            by[(k, v.strip()[:100])]+=1
for (k,v),c in sorted(by.items()):
    print(f'  {c:4d}  [{k}] {v}')
print('--- brush-field "1776" rows:', sum(1 for r in hits if isinstance(r.get('brush'),str) and pat.search(r['brush'])))
