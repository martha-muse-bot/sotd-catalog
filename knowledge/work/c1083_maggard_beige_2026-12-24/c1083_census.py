import json, glob, re, collections
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    d=json.load(open(f))
    rows += d if isinstance(d,list) else d.get('rows',d.get('data',[]))
print('rows:',len(rows))
# find field names
print('keys:', sorted(rows[0].keys()))
beige=[]; plisson=[]
for r in rows:
    blob=json.dumps(r).lower()
    if 'beige' in blob: beige.append(r)
    if 'plisson' in blob: plisson.append(r)
print('beige rows:',len(beige),'plisson rows:',len(plisson))
def show(rs,label,n=60):
    print('---',label)
    c=collections.Counter()
    for r in rs:
        for k,v in r.items():
            if isinstance(v,str) and ('beige' in v.lower() or 'plisson' in v.lower()):
                c[(k,v.strip())]+=1
    for (k,v),n_ in c.most_common(n):
        print(f'{n_:4d}  [{k}] {v}')
show(beige,'BEIGE')
show(plisson,'PLISSON')
json.dump({'beige':beige,'plisson':plisson},open('c1083_census_rows.json','w'),default=str)
