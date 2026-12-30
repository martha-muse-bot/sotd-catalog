import json, glob, re
from collections import Counter
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
rows = []
for f in files:
    d = json.load(open(f))
    rows.extend(d if isinstance(d, list) else d.get('rows', []))
def field_strings(r):
    out = []
    for k,v in r.items():
        if k in ('notes','note'): continue
        if isinstance(v, dict):
            for vv in v.values():
                if isinstance(vv, list): out.extend(str(x) for x in vv)
                else: out.append(str(vv))
        elif isinstance(v, list):
            out.extend(str(x) for x in v)
        else:
            out.append(str(v or ''))
    return out
def genuine(r):
    for s in field_strings(r):
        sl = s.lower()
        if 'stirling' in sl and re.search(r'\boil\b', sl) and 'toilette' not in sl:
            return s
    return None
r25 = [(r.get('thread_date'), r.get('author'), genuine(r)) for r in rows if genuine(r) and str(r.get('thread_date') or '')[:4]=='2025']
print('2025 genuine rows:', len(r25))
print('authors:', Counter(a for _,a,_ in r25).most_common(10))
print('months:', Counter(d[:7] for d,_,_ in r25))
print('distinct strings:', Counter(s for _,_,s in r25).most_common(10))
