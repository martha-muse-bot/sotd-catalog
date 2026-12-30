import json, glob, re, collections
files = sorted(glob.glob('sotd_20*_full.json'))
pats = {'maize': re.compile(r'maize', re.I), 'demaranville': re.compile(r'demaranville', re.I),
        'loper': re.compile(r'loper', re.I)}
for name, pat in pats.items():
    rows = []
    for f in files:
        data = json.load(open(f))
        for r in data:
            if pat.search(json.dumps(r)):
                rows.append((f, r))
    print(f"== {name}: {len(rows)} raw hits")
    cnt = collections.Counter(); authors = collections.Counter(); years = collections.Counter()
    for f, r in rows:
        b = (r.get('brush') or '') or ''
        if pat.search(b):
            cnt[b] += 1
        authors[r.get('author') or ''] += 1
        years[str(r.get('thread_date') or '')[:4]] += 1
    for k, v in cnt.most_common(10):
        print('   ', v, repr(k[:170]))
    print('    authors:', authors.most_common(8), ' years:', dict(sorted(years.items())))
# GP: brush-field qualified, SBS context only
print("== gp (brush field, SBS-qualified):")
cnt = collections.Counter(); authors = collections.Counter()
for f in files:
    data = json.load(open(f))
    for r in data:
        b = (r.get('brush') or '') or ''
        if re.search(r'\bgp\b', b, re.I) and re.search(r'summer break|sbs', b, re.I):
            cnt[b] += 1; authors[r.get('author') or ''] += 1
print('    rows:', sum(cnt.values()))
for k, v in cnt.most_common(12):
    print('   ', v, repr(k[:170]))
print('    authors:', authors.most_common(8))
