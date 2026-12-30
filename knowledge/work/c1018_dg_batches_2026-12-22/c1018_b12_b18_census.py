import json, glob, re, collections

rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print('corpus rows:', len(rows))
print('max thread_date:', max(r.get('thread_date','') for r in rows))

def field(r, k):
    v = r.get(k)
    return v if isinstance(v, str) else ''

# B12..B19+ brush-field rows; careful: B1 matches B10..B19, so use regex word boundary
for b in ['B12','B13','B14','B15','B16','B17','B18','B19','B20']:
    pat = re.compile(r'\b'+b+r'\b', re.I)
    hits = [r for r in rows if pat.search(field(r,'brush'))]
    # exclude DG-adjacent false positives? keep all, print top strings
    print(f'\n== brush-field {b}: {len(hits)} rows, {len(set(r["author"] for r in hits))} authors')
    if hits:
        print('  first:', min(field(r,'thread_date') for r in hits), ' last:', max(field(r,'thread_date') for r in hits))
        print('  years:', sorted(collections.Counter(field(r,'thread_date')[:4] for r in hits).items()))
        print('  authors:', collections.Counter(r['author'] for r in hits).most_common(8))
        print('  top strings:')
        for s, n in collections.Counter(field(r,'brush') for r in hits).most_common(15):
            print(f'    {n:4d}  {s!r}')
        # descriptors
        desc = collections.Counter()
        for r in hits:
            t = field(r,'brush').lower()
            for d in ('2 band','two band','fan','bulb','hybrid','gel','scritch','silvertip','manchurian','26mm','28mm','24mm','30mm'):
                if d in t: desc[d]+=1
        print('  descriptors:', desc.most_common())

# (1017) exact string
print('\n== (1017) "Summer Break Soaps SHD Badger" exact brush rows:')
for r in rows:
    if 'summer break' in field(r,'brush').lower() and 'shd' in field(r,'brush').lower():
        print(' ', r['author'], r.get('thread_date'), '|', repr(field(r,'brush')), '| notes:', re.sub(r'\s+',' ',field(r,'notes'))[:200])

# B19+ anywhere in brush field
print('\n== B19/B20/B21 brush rows (any):')
for r in rows:
    if re.search(r'\bB(19|20|21|22)\b', field(r,'brush'), re.I):
        print(' ', r['author'], r.get('thread_date'), '|', repr(field(r,'brush')))
