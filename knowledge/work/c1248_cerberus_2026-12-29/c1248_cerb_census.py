import json, glob, re
from collections import Counter
field_hits=Counter()
examples={}
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    d=json.load(open(f))
    rows=d if isinstance(d,list) else d.get('rows',d.get('data',[]))
    for r in rows:
        for k,v in r.items():
            if isinstance(v,str) and 'cerberus' in v.lower():
                field_hits[k]+=1
                if k not in examples:
                    i=v.lower().find('cerberus')
                    examples[k]=(f.split('/')[-1], r.get('author'), r.get('thread_date'), v[max(0,i-60):i+80])
print("FIELD HITS:", dict(field_hits))
for k,(f,a,dt,ctx) in examples.items():
    print(f"\n{k}: {f} {a} {dt}\n  ...{ctx!r}")
# brush-field rows in detail
print("\n--- brush-field rows ---")
n=0
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    d=json.load(open(f))
    rows=d if isinstance(d,list) else d.get('rows',d.get('data',[]))
    for r in rows:
        b=r.get('brush') or ''
        if 'cerberus' in b.lower():
            n+=1
            print(f"  {f.split('/')[-1]} {r.get('author')} {r.get('thread_date')}: {b!r}")
print("brush-field total:", n)
