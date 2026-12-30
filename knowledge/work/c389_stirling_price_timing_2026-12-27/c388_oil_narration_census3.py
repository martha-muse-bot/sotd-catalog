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
def genuine_stirling_oil(r):
    # word-boundary 'oil' + 'stirling' in the same field string, excluding 'Toilette'
    for s in field_strings(r):
        sl = s.lower()
        if 'stirling' in sl and re.search(r'\boil\b', sl) and 'toilette' not in sl:
            return s
    return None
c = Counter(); post = []
for r in rows:
    s = genuine_stirling_oil(r)
    if s:
        yr = str(r.get('thread_date') or '')[:4]
        c[yr] += 1
        if str(r.get('thread_date') or '') >= '2026-07-08':
            post.append((r.get('thread_date'), r.get('author'), s))
print('genuine Stirling beard/pre-shave oil field rows by year:', dict(sorted(c.items())))
print('post-2026-07-08 genuine rows:', len(post))
for d,a,s in post: print(' ', d, a, '|', s)
# Also check pre-shave field specifically and 'beard oil' phrasing anywhere
