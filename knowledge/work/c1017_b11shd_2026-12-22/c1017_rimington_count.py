import json, glob, re, collections
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
def br(r): return r.get('brush') or ''

# Rimington family: rimington | rimmington | remington in brush field
fam=[r for r in rows if re.search(r'rim+ington|remington', br(r).lower())]
print('Rimington-family brush rows:', len(fam))
print('spellings:', collections.Counter(br(r) for r in fam).most_common())
print('authors:', collections.Counter(r['author'] for r in fam).most_common())
print('with B11 knot:', sum(1 for r in fam if 'b11' in br(r).lower()), '| without knot named:', sum(1 for r in fam if 'b11' not in br(r).lower()))
print('dates:', min((r.get('thread_date') or '') for r in fam), '->', max((r.get('thread_date') or '') for r in fam))

# Ramjet615 SBS + B11 rows: named-handle vs handle-less
rj=[r for r in rows if r['author']=='Ramjet615' and 'b11' in br(r).lower() and ('summer break' in br(r).lower() or br(r).startswith('SBS'))]
print('\nRamjet615 SBS+B11 rows:', len(rj))
named=[r for r in rj if re.search(r'rim+ington|remington', br(r).lower())]
print('  named Rimington-family:', len(named))
print('  handle-less (no Rimington token):', len(rj)-len(named))
for r in rj:
    if not re.search(r'rim+ington|remington', br(r).lower()):
        print('   ', r.get('thread_date'), '|', br(r))
# his other SBS handles with DG knots, for the exclusion argument
print('\nRamjet615 SBS rows with DG B13/B14 knots (named handles):')
for s,n in collections.Counter(br(r) for r in rows if r['author']=='Ramjet615' and ('b13' in br(r).lower() or 'b14' in br(r).lower()) and ('summer break' in br(r).lower() or br(r).startswith('SBS'))).most_common():
    print(f'  {n:3d}  {s!r}')
# Elkhorn knot check
elk=[r for r in rows if r['author']=='Ramjet615' and 'elkhorn' in br(r).lower().replace(' ','') or (r['author']=='Ramjet615' and 'elk horn' in br(r).lower())]
print('\nRamjet615 Elkhorn rows:', len(elk))
for s,n in collections.Counter(br(r) for r in elk).most_common():
    print(f'  {n:3d}  {s!r}')
