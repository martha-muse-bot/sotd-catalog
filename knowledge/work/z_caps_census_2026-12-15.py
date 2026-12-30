import json, glob, re, collections
FIELDS=['razor','blade','brush','soap','preshave','aftershave','fragrance','bowl','other']
pat=re.compile(r'\b[A-Z][A-Z0-9]{1,}(?:-[A-Z0-9]+)?\b')
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    d=json.load(open(f)); rows.extend(d)
print('total rows', len(rows))
new=[r for r in rows if (r.get('thread_date') or '')>='2026-10-30']
print('rows >=2026-10-30:', len(new), 'max date:', max(r.get('thread_date') or '' for r in rows))
tok=collections.Counter(); ex=collections.defaultdict(list); authors=collections.defaultdict(set)
for r in new:
    for fld in FIELDS:
        v=r.get(fld)
        if not v or not isinstance(v,str): continue
        for m in pat.findall(v):
            # drop pure numbers and common words that are just caps by style
            if m.isdigit(): continue
            tok[m]+=1; authors[m].add(r.get('author'))
            if len(ex[m])<3: ex[m].append((fld, v[:110], r.get('author'), r.get('thread_date')))
# tokens already in glossary.md
gloss=open('/home/hatch/workspace/sotd/knowledge/glossary.md').read()
recorded=set(re.findall(r'\b[A-Z][A-Z0-9]{1,}\b', gloss))
out=[]
for t,c in tok.most_common():
    if t in recorded: continue
    out.append((t,c,len(authors[t])))
print('new tokens (not in glossary.md):', len(out))
for t,c,na in out:
    print(f'{t}\t{c}\t{na} authors\t{ex[t][0]}')
json.dump({'tokens':[(t,c,sorted(authors[t])) for t,c,_ in out], 'examples':{t:[list(e) for e in ex[t]] for t,_,_ in out}}, open('z_caps_census_2026-12-15.json','w'), indent=1)
