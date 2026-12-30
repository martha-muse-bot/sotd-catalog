import json, glob, re
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
rows = []
for f in files:
    rows.extend(json.load(open(f)))
print('rows:', len(rows), 'max thread_date:', max(r.get('thread_date','') for r in rows))
FIELDS = ['razor','blade','soap','aftershave','fragrance','brush','other']
def val(r, f):
    v = r.get(f)
    return v if isinstance(v, str) else (json.dumps(v) if v is not None else '')
def field_hits(term, fields=FIELDS):
    t = term.lower()
    return [r for r in rows if any(t in val(r, f).lower() for f in fields)]
# (228) Relic / Norse Viking
for term in ['relic', 'norse viking']:
    hits = field_hits(term)
    print(f"--- '{term}': {len(hits)} field hits")
    for r in hits[:6]:
        print(' ', r.get('thread_date'), r.get('author'), {f: val(r, f) for f in FIELDS if term in val(r, f).lower()})
# (181) Seaforth anywhere in dataset (for context; HoM snapshot check comes later)
hits = field_hits('seaforth')
print('--- seaforth:', len(hits))
# Twilight Rose dataset strings
hits = field_hits('twilight rose')
print('--- twilight rose:', len(hits))
for r in hits[:5]:
    print(' ', r.get('thread_date'), r.get('author'), {f: val(r, f) for f in FIELDS if 'twilight' in val(r, f).lower()})
# (302) Dublin Rose vs Twilight Rose: any 'rose' TBS strings beyond Dublin Rose?
hits = [r for r in rows if 'black stuff' in ' '.join(val(r, f) for f in FIELDS).lower()]
print('--- TBS brand strings:', len(hits))
# notes-mining slice >= 2026-11-20
pats = [r'formerly', r'used to be', r'rebrand', r'now called', r'\baka\b', r'same as', r'bought out', r'\bclosed\b', r'discontinued', r'renamed', r'now known as']
new = [r for r in rows if (r.get('thread_date') or '') >= '2026-11-20']
print('--- notes-mining slice >=2026-11-20:', len(new), 'rows')
nh = [r for r in new if any(re.search(p, (r.get('notes') or ''), re.I) for p in pats)]
print('pattern hits:', len(nh))
for r in nh[:10]:
    print(' ', r.get('thread_date'), r.get('author'), (r.get('notes') or '')[:200])
