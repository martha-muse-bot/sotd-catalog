import json, glob, re, collections

rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print('corpus rows:', len(rows))
print('max thread_date:', max(r.get('thread_date','') for r in rows))

def field(r, k):
    v = r.get(k)
    return v if isinstance(v, str) else ''

# 1. All brush-field B11 rows
b11 = [r for r in rows if 'b11' in field(r,'brush').lower()]
print('\n== brush-field B11 rows:', len(b11))
c = collections.Counter(field(r,'brush') for r in b11)
for s, n in c.most_common():
    print(f'  {n:4d}  {s!r}')
print('authors:', collections.Counter(r['author'] for r in b11).most_common())
print('years:', collections.Counter(field(r,'thread_date')[:4] for r in b11).most_common())

# 2. B11 anywhere else (non-brush fields)
other = [r for r in rows if 'b11' in (field(r,'notes')+field(r,'other')+field(r,'soap')+field(r,'aftershave')+field(r,'razor')+field(r,'blade')).lower() and 'b11' not in field(r,'brush').lower()]
print('\n== B11 outside brush field:', len(other))
for r in other[:20]:
    print(' ', r['author'], r.get('thread_date'), '| brush:', field(r,'brush')[:60], '| notes-snip:', re.sub(r'\s+',' ',field(r,'notes'))[:120])

# 3. SHD in brush field
shd = [r for r in rows if 'shd' in field(r,'brush').lower()]
print('\n== brush-field SHD rows:', len(shd))
c2 = collections.Counter(field(r,'brush') for r in shd)
for s, n in c2.most_common(40):
    print(f'  {n:4d}  {s!r}')

# 4. Ramjet615: all rows + his SBS brush strings
rj = [r for r in rows if r['author']=='Ramjet615']
print('\n== Ramjet615 rows:', len(rj), 'years:', collections.Counter(field(r,'thread_date')[:4] for r in rj).most_common())
print('his brush strings:')
for s, n in collections.Counter(field(r,'brush') for r in rj).most_common():
    print(f'  {n:4d}  {s!r}')

# 5. Rimington / Elkhorn SBS brush rows (any author)
for tok in ('rimington','elkhorn'):
    hits=[r for r in rows if tok in field(r,'brush').lower()]
    print(f'\n== brush-field {tok!r}: {len(hits)}')
    for s, n in collections.Counter(field(r,'brush') for r in hits).most_common():
        print(f'  {n:4d}  {s!r}')
    print('  authors:', collections.Counter(r['author'] for r in hits).most_common())

# 6. Ramjet615 rows mentioning B11 anywhere + his 2025-06-06 row
print('\n== Ramjet615 B11 rows:')
for r in rj:
    if 'b11' in (field(r,'brush')+field(r,'notes')+field(r,'other')).lower():
        print(' ', r.get('thread_date'), '| brush:', field(r,'brush'), '| notes:', re.sub(r'\s+',' ',field(r,'notes'))[:200])
