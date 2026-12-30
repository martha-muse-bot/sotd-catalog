import json, glob, re, collections

rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))

def field(r, k):
    v = r.get(k)
    return v if isinstance(v, str) else ''

DG_CTX = re.compile(r'declaration|\bdg\b|dogwood|dogclaration|bristle brushwerks|prometheus|mojo|wolf whiskers|billy goat|farvour|muninn|summer break|letitroll|rocksalt', re.I)
ZEN = re.compile(r'zenith', re.I)

for b in ['B12','B13','B14','B15','B16','B17','B18']:
    pat = re.compile(r'\b'+b+r'\b', re.I)
    hits = [r for r in rows if pat.search(field(r,'brush'))]
    dg = [r for r in hits if DG_CTX.search(field(r,'brush'))]
    zen = [r for r in hits if ZEN.search(field(r,'brush'))]
    other = [r for r in hits if not DG_CTX.search(field(r,'brush')) and not ZEN.search(field(r,'brush'))]
    print(f'\n== {b}: total {len(hits)} | DG-ctx {len(dg)} | Zenith {len(zen)} | other {len(other)}')
    if dg:
        print(f'  DG first: {min(field(r,"thread_date") for r in dg)} last: {max(field(r,"thread_date") for r in dg)}')
        print('  DG years:', sorted(collections.Counter(field(r,'thread_date')[:4] for r in dg).items()))
        print('  DG authors:', len(set(r['author'] for r in dg)), collections.Counter(r['author'] for r in dg).most_common(5))
        print('  DG first 3 rows:')
        for r in sorted(dg, key=lambda r: field(r,'thread_date'))[:3]:
            print('   ', r['author'], r.get('thread_date'), '|', repr(field(r,'brush')))
    if other:
        print('  OTHER rows (non-DG, non-Zenith):')
        for s, n in collections.Counter(field(r,'brush') for r in other).most_common(10):
            print(f'    {n:4d}  {s!r}')
    if zen:
        print('  Zenith first:', min(field(r,'thread_date') for r in zen), '| Zenith top:', collections.Counter(field(r,'brush') for r in zen).most_common(3))

# early anomaly rows in detail
print('\n== anomaly rows: B12 2019, B14 pre-2021, B16 2019, B17 pre-2024 ==')
for b, upto in [('B12','2020-01-01'),('B14','2021-01-01'),('B16','2022-01-01'),('B17','2024-01-01')]:
    pat = re.compile(r'\b'+b+r'\b', re.I)
    for r in sorted([r for r in rows if pat.search(field(r,'brush')) and field(r,'thread_date') < upto], key=lambda r: field(r,'thread_date')):
        print(' ', b, r['author'], r.get('thread_date'), '|', repr(field(r,'brush')))
