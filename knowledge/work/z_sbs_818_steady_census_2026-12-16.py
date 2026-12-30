import json, re, collections
rows=[]
for y in range(2016,2027):
    d=json.load(open(f'/home/hatch/workspace/sotd/sotd_{y}_full.json'))
    rows+= d if isinstance(d,list) else d.get('rows',[])
print('rows', len(rows))
# Steady strings in soap/aftershave/fragrance/other/notes
fields=['soap','aftershave','fragrance','brush','other','notes']
pat=re.compile(r'steady', re.I)
hits=collections.Counter()
examples={}
for r in rows:
    for f in fields:
        v=r.get(f) or ''
        v=v if isinstance(v,str) else json.dumps(v)
        if pat.search(v):
            hits[f]+=1
            examples.setdefault(f, []).append((r.get('thread_date',''), r.get('author',''), v[:160]))
for f,c in hits.items():
    print(f, c)
    for e in examples[f][:25]:
        print('   ', e)
# distinct soap/aftershave/fragrance strings containing steady
for f in ('soap','aftershave','fragrance'):
    c=collections.Counter()
    for r in rows:
        v=(r.get(f) or '')
        if pat.search(v):
            c[v.strip()]+=1
    print('== distinct', f, len(c))
    for s,n in c.most_common(30):
        print(f'   {n}x {s!r}')
