import json, glob, re, collections
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(f) as fh:
        rows.extend(json.load(fh))
print("rows:", len(rows))
dates=[r.get('thread_date','') for r in rows if r.get('thread_date')]
print("max thread_date:", max(dates))

def flat(r):
    parts=[]
    for k,v in r.items():
        if isinstance(v,str): parts.append(v)
    return ' | '.join(parts)

# All rows mentioning broom anywhere
broom=[r for r in rows if 'broom' in flat(r).lower()]
print("rows mentioning 'broom':", len(broom))
cnt=collections.Counter()
for r in broom:
    cnt[(r.get('brush') or '').strip().lower()] += 1
for k,v in cnt.most_common(30):
    print(f"  {v:4d}  {k!r}")
print("--- all broom rows (brush + notes verbatim) ---")
for r in sorted(broom, key=lambda x: (x.get('thread_date') or '', x.get('author') or '')):
    print(r.get('thread_date'), '|', r.get('author'), '| BRUSH:', (r.get('brush') or ''), '| NOTES:', (r.get('notes') or '')[:400].replace('\n',' / '))

# Turn N Shave rows generally (brand context)
tns=[r for r in rows if 'turn n shave' in flat(r).lower() or 'turnnshave' in flat(r).lower()]
print("rows mentioning Turn N Shave:", len(tns))
cnt2=collections.Counter((r.get('brush') or '').strip().lower() for r in tns)
print("distinct TNS brush strings:", len(cnt2))
for k,v in cnt2.most_common(40):
    print(f"  {v:4d}  {k!r}")
print("--- TNS authors ---")
print(collections.Counter(r.get('author') for r in tns).most_common(20))
