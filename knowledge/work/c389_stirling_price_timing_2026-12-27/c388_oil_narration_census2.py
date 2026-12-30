import json, glob, re
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
rows = []
for f in files:
    d = json.load(open(f))
    rows.extend(d if isinstance(d, list) else d.get('rows', []))
print('corpus rows:', len(rows))
# Field-level: any field mentions Stirling + oil (beard oil / pre-shave oil)
def has_stirling_oil(r):
    for k,v in r.items():
        if k in ('notes','note'): continue
        s = str(v or '')
        if 'stirling' in s.lower() and 'oil' in s.lower():
            return s
    return None
post = []
for r in rows:
    d = str(r.get('thread_date') or r.get('date') or '')
    if d >= '2026-07-08' and has_stirling_oil(r):
        post.append(r)
print('post-2026-07-08 rows with a Stirling+oil FIELD string:', len(post))
for r in post:
    print(r.get('thread_date'), r.get('author'), '|', {k: r.get(k) for k in r if k not in ('notes',) and r.get(k) and 'stirling' in str(r.get(k)).lower() and 'oil' in str(r.get(k)).lower()})
# Notes narration: post-Jul-2026 notes mentioning Stirling oil + change language
pat = re.compile(r'(reformulat|new formula|changed|different (blend|formula)|argan|pumpkin seed|babassu|no longer|used to (have|contain)|2 ?oz|3 ?oz)', re.I)
narr = []
for r in rows:
    d = str(r.get('thread_date') or r.get('date') or '')
    note = str(r.get('notes') or '')
    if d >= '2026-07-08' and 'stirling' in note.lower() and 'oil' in note.lower() and pat.search(note):
        narr.append(r)
print('post-Jul-2026 notes narrating Stirling oil change:', len(narr))
for r in narr:
    note = str(r.get('notes') or '')
    m = pat.search(note)
    i = max(0, m.start()-120)
    print('---', r.get('thread_date'), r.get('author'))
    print(note[i:m.end()+200].replace('\n',' ')[:400])
# All-time Stirling oil field rows count by year (for context)
from collections import Counter
c = Counter()
for r in rows:
    if has_stirling_oil(r):
        c[str(r.get('thread_date') or '')[:4]] += 1
print('Stirling-oil field rows by year:', dict(sorted(c.items())))
