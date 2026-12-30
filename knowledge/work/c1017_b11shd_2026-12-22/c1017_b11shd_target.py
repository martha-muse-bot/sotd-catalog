import json, glob, re, collections

rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))

def br(r): return r.get('brush') or ''

# A. brush strings containing BOTH b11 and shd
both=[r for r in rows if 'b11' in br(r).lower() and 'shd' in br(r).lower()]
print('== B11+SHD brush rows:', len(both))
for s,n in collections.Counter(br(r) for r in both).most_common():
    print(f'  {n:4d}  {s!r}')
print('authors:', collections.Counter(r['author'] for r in both).most_common())
print('years:', collections.Counter((r.get('thread_date') or '')[:4] for r in both).most_common())

# B. SHD + DG/Declaration brush rows, any author
dgshd=[r for r in rows if 'shd' in br(r).lower() and ('dg' in br(r).lower() or 'declaration' in br(r).lower())]
print('\n== SHD + DG/Declaration brush rows:', len(dgshd))
for s,n in collections.Counter(br(r) for r in dgshd).most_common():
    print(f'  {n:4d}  {s!r}')
print('authors:', collections.Counter(r['author'] for r in dgshd).most_common())

# C. Ramjet615 SBS handle-less B11 rows (no town/handle token)
rj=[r for r in rows if r['author']=='Ramjet615']
print('\n== Ramjet615 SBS brush rows (all):')
for s,n in collections.Counter(br(r) for r in rj if 'summer break' in br(r).lower() or br(r).startswith('SBS')).most_common():
    print(f'  {n:4d}  {s!r}')

# D. Ramjet615 notes on the 2025-06-06 row, full text
for r in rj:
    if (r.get('thread_date') or '')=='2025-06-06':
        print('\n== 2025-06-06 row full notes:')
        print(r.get('notes'))
        print('brush:', br(r), '| soap:', r.get('soap'), '| as:', r.get('aftershave'))
# E. his 2025-11-05 row full notes
for r in rj:
    if (r.get('thread_date') or '')=='2025-11-05':
        print('\n== 2025-11-05 row full notes:')
        print(r.get('notes'))
        print('brush:', br(r))
# F. his 2022-06-16 #SHD row full notes
for r in rj:
    if (r.get('thread_date') or '')=='2022-06-16':
        print('\n== 2022-06-16 row full notes:')
        print((r.get('notes') or '')[:600])
        print('brush:', br(r))
