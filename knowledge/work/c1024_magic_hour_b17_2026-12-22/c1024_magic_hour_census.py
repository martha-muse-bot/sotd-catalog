import json, glob, re, collections
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print('corpus rows:', len(rows))
print('max thread_date:', max(r.get('thread_date','') for r in rows))

def field(r,k):
    v=r.get(k); return v if isinstance(v,str) else ''

mh=re.compile(r'magic\s*hour', re.I)
hits=[r for r in rows if mh.search(field(r,'brush'))]
print('\n== brush-field "Magic Hour": %d rows, %d authors' % (len(hits), len(set(r['author'] for r in hits))))
print('years:', sorted(collections.Counter(field(r,'thread_date')[:4] for r in hits).items()))
print('authors:', collections.Counter(r['author'] for r in hits).most_common(30))

print('\n-- batch tags on Magic Hour brush rows --')
btags=collections.Counter()
for r in hits:
    m=re.findall(r'\bB\d{1,2}\b', field(r,'brush'))
    btags[tuple(m) if m else ('(none)',)]+=1
for k,v in btags.most_common(): print(' ', k, v)

print('\n-- ALL Magic Hour brush rows, chronological --')
for r in sorted(hits, key=lambda r:(field(r,'thread_date'), r['author'])):
    notes=re.sub(r'\s+',' ',field(r,'notes'))[:200]
    print(f"{field(r,'thread_date')}  {r['author']:20s} | {field(r,'brush')!r} | notes: {notes}")

print('\n-- BourbonInExile ALL brush rows mentioning DG / B-batch / Magic Hour --')
for r in sorted(rows, key=lambda r: field(r,'thread_date')):
    if r['author']=='BourbonInExile' and re.search(r'declaration|magic hour|\bB\d{1,2}\b', field(r,'brush'), re.I):
        print(f"{field(r,'thread_date')}  | {field(r,'brush')!r} | notes: {re.sub(r'\\s+',' ',field(r,'notes'))[:200]}")

print('\n-- BourbonInExile rows, any field, "Magic Hour" --')
for r in sorted(rows, key=lambda r: field(r,'thread_date')):
    if r['author']=='BourbonInExile' and mh.search(field(r,'notes')):
        print(f"{field(r,'thread_date')}  | brush: {field(r,'brush')!r} | notes: {re.sub(r'\\s+',' ',field(r,'notes'))[:260]}")

print('\n-- "Magic Hour" in notes field (any author, brush not matching) --')
for r in sorted(rows, key=lambda r: field(r,'thread_date')):
    if mh.search(field(r,'notes')) and not mh.search(field(r,'brush')):
        print(f"{field(r,'thread_date')}  {r['author']:20s} | brush: {field(r,'brush')!r} | notes: {re.sub(r'\\s+',' ',field(r,'notes'))[:200]}")

print('\n-- B17 rows by BourbonInExile (any field) --')
for r in sorted(rows, key=lambda r: field(r,'thread_date')):
    if r['author']=='BourbonInExile' and re.search(r'\bB17\b', field(r,'brush')+' '+field(r,'notes'), re.I):
        print(f"{field(r,'thread_date')}  | brush: {field(r,'brush')!r} | notes: {re.sub(r'\\s+',' ',field(r,'notes'))[:200]}")

print('\n-- "Magic Hour" in soap/aftershave/fragrance fields (is it a scent too?) --')
for k in ('soap','aftershave','fragrance'):
    c=[r for r in rows if mh.search(field(r,k))]
    print(f"  {k}: {len(c)} rows, {len(set(r['author'] for r in c))} authors")
