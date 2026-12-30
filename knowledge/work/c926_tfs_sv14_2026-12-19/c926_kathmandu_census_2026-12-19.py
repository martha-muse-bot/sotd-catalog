import json, glob, re
from collections import Counter
FIELDS=['razor','blade','brush','soap','preshave','aftershave','fragrance','bowl','other']
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows+=json.load(open(f))
print('total rows:', len(rows))
pat=re.compile(r'kathmandu', re.I)
hits=[r for r in rows if any(isinstance(r.get(f),str) and pat.search(r[f]) for f in FIELDS+['notes'])]
print('any-field Kathmandu rows:', len(hits))
fc=Counter(); authors=Counter(); years=Counter()
for r in hits:
    for f in FIELDS:
        if isinstance(r.get(f),str) and pat.search(r[f]):
            fc[f]+=1
    authors[r['author']]+=1
    years[(r.get('thread_date') or '')[:4]]+=1
print('by field:', dict(fc))
print('by year:', dict(sorted(years.items())))
print('authors:', authors.most_common(15))
for r in sorted(hits, key=lambda x: x.get('thread_date') or ''):
    segs=[]
    for f in FIELDS:
        if isinstance(r.get(f),str) and pat.search(r[f]):
            segs.append(f'{f}={r[f]!r}')
    print(r.get('thread_date'), r['author'], ' | '.join(segs))
