import json, glob, re, collections
files = sorted(glob.glob('sotd_20*_full.json'))
fields = ['razor','blade','brush','soap','preshave','aftershave','fragrance','bowl','other']
rows = []
for f in files:
    with open(f) as fh:
        d = json.load(fh)
    for r in d:
        r['_file'] = f
        rows.append(r)
print('corpus rows:', len(rows))
fig = [r for r in rows if any(isinstance(r.get(fl),str) and 'figaro' in r[fl].lower() for fl in fields+['notes'])]
print('figaro any-field rows:', len(fig))
mil = [r for r in rows if any(isinstance(r.get(fl),str) and 'milmil' in r[fl].lower() for fl in fields+['notes'])]
print('milmil any-field rows:', len(mil))
monsieur = [r for r in rows if any(isinstance(r.get(fl),str) and 'monsieur' in r[fl].lower() for fl in fields+['notes'])]
print('monsieur any-field rows:', len(monsieur))
# distinct field strings containing figaro
c = collections.Counter()
for r in fig:
    for fl in fields:
        v = r.get(fl)
        if isinstance(v,str) and 'figaro' in v.lower():
            c[(fl, v.strip())] += 1
for (fl,v),n in sorted(c.items(), key=lambda x:-x[1]):
    print(f'{n:4d} [{fl}] {v!r}')
print('--- authors of figaro rows ---')
print(collections.Counter(r['author'] for r in fig))
print('--- milmil strings ---')
c2 = collections.Counter()
for r in mil:
    for fl in fields:
        v = r.get(fl)
        if isinstance(v,str) and 'milmil' in v.lower():
            c2[(fl, v.strip())] += 1
for (fl,v),n in sorted(c2.items(), key=lambda x:-x[1]):
    print(f'{n:4d} [{fl}] {v!r}')
print('--- monsieur strings ---')
c3 = collections.Counter()
for r in monsieur:
    for fl in fields:
        v = r.get(fl)
        if isinstance(v,str) and 'monsieur' in v.lower():
            c3[(fl, v.strip())] += 1
for (fl,v),n in sorted(c3.items(), key=lambda x:-x[1]):
    print(f'{n:4d} [{fl}] {v!r}')
