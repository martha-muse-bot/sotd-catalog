import json, re, glob
from collections import Counter, defaultdict
rows=[]
for f in sorted(glob.glob('sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print("total rows:", len(rows))
code_re = re.compile(r'\b(SB|D)-(\d{1,4})\b', re.I)
hits=defaultdict(list)
for r in rows:
    for fld in ('razor','blade','soap','aftershave','fragrance','other'):
        v=r.get(fld) or ''
        if isinstance(v, dict): v = v.get('text','') or ''
        if not isinstance(v, str): continue
        for m in code_re.finditer(v):
            hits[(m.group(1).upper(), m.group(2))].append((r.get('thread_date','')[:10], r.get('author',''), fld, v))
print("distinct codes in dataset:", len(hits))
out={}
for k in sorted(hits, key=lambda k:(k[0], int(k[1]))):
    h=hits[k]
    authors=len(set(a for _,a,_,_ in h))
    fields=Counter(f for _,_,f,_ in h)
    dates=sorted(d for d,_,_,_ in h)
    print(f"{k[0]}-{k[1]}: {len(h)} rows / {authors} authors / {dates[0]}->{dates[-1]} / fields {dict(fields)}")
    seen=set()
    for d,a,f,v in h:
        if v not in seen:
            seen.add(v); print("    e.g.", a, d, "|", v[:130])
        if len(seen)>=3: break
    out['-'.join(k)] = h
json.dump(out, open('knowledge/work/c784_code_census.json','w'), indent=1)
