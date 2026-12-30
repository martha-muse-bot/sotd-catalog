import json, glob, re, collections
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows += json.load(open(f))
print('rows:', len(rows), 'max:', max(r.get('thread_date','') for r in rows))
pat=re.compile(r'red\s*crush', re.I)
hits=[r for r in rows if any(isinstance(v,str) and pat.search(v) for v in r.values())]
print('any-field "red crush" rows:', len(hits))
by=collections.Counter()
for r in hits:
    for k,v in r.items():
        if isinstance(v,str) and pat.search(v):
            by[(k, v.strip()[:90])]+=1
for (k,v),c in sorted(by.items()):
    print(f'  {c:4d}  [{k}] {v}')
# brush-field WWBW-qualified
print('--- authors of any-field hits:', collections.Counter(r.get('author','?') for r in hits))
# bare "crush" brush-field check for WWBW context
pat2=re.compile(r'\bcrush\b', re.I)
hits2=[r for r in rows if isinstance(r.get('brush'),str) and pat2.search(r['brush'])]
print('brush-field "crush" rows:', len(hits2))
for r in hits2[:40]:
    print('  ', r.get('thread_date'), r.get('author'), '|', r.get('brush','')[:110])
