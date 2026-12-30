import json, glob, re, collections
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print('corpus rows:', len(rows))
print('max thread_date:', max(r.get('thread_date','') for r in rows))

def field(r,k):
    v=r.get(k); return v if isinstance(v,str) else ''

pat=re.compile(r'\bB17\b', re.I)
hits=[r for r in rows if pat.search(field(r,'brush'))]
print('\n== brush-field B17: %d rows, %d authors' % (len(hits), len(set(r['author'] for r in hits))))
print('years:', sorted(collections.Counter(field(r,'thread_date')[:4] for r in hits).items()))
print('authors:', collections.Counter(r['author'] for r in hits).most_common(20))
print('\n-- ALL B17 rows, chronological --')
for r in sorted(hits, key=lambda r:(field(r,'thread_date'), r['author'])):
    notes=re.sub(r'\s+',' ',field(r,'notes'))[:220]
    print(f"{field(r,'thread_date')}  {r['author']:20s} | {field(r,'brush')!r} | notes: {notes}")

print('\n-- notes-field "B17" mentions (any field) --')
for r in rows:
    if re.search(r'\bB17\b', field(r,'notes'), re.I) and not pat.search(field(r,'brush')):
        print(f"{field(r,'thread_date')}  {r['author']:20s} | brush: {field(r,'brush')!r} | notes: {re.sub(r'\\s+',' ',field(r,'notes'))[:220]}")

print('\n-- "pass around" / "on loan" rows mentioning ShavingInCT or B17 --')
for r in rows:
    n=field(r,'notes').lower()
    if ('pass around' in n or 'passaround' in n or 'on loan' in n) and ('b17' in n or 'shavinginct' in n or 'shavingin' in field(r,'brush').lower()):
        print(f"{field(r,'thread_date')}  {r['author']:20s} | brush: {field(r,'brush')!r} | notes: {re.sub(r'\\s+',' ',field(r,'notes'))[:260]}")

print('\n-- ShavingInCT brush rows with DG B-batch tokens, 2023-2026 --')
for r in sorted(rows, key=lambda r: field(r,'thread_date')):
    if r['author']=='ShavingInCT' and re.search(r'\bB1[2-9]\b', field(r,'brush'), re.I):
        print(f"{field(r,'thread_date')}  | {field(r,'brush')!r} | notes: {re.sub(r'\\s+',' ',field(r,'notes'))[:160]}")

print('\n-- B19 watch --')
for r in rows:
    if re.search(r'\bB19\b', field(r,'brush'), re.I):
        print(' ', r['author'], field(r,'thread_date'), '|', repr(field(r,'brush')))
