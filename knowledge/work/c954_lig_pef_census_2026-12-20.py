import json, glob, re, collections

files = sorted(glob.glob('sotd_*.json'))
FIELDS = ['razor','blade','brush','soap','preshave','aftershave','fragrance','bowl','other']
total = 0
hits = collections.defaultdict(list)  # term -> list of (file, author, thread_date, field, value)
for f in files:
    try:
        rows = json.load(open(f))
    except Exception as e:
        print('SKIP', f, e); continue
    total += len(rows)
    for r in rows:
        for fld in FIELDS:
            v = r.get(fld)
            if not v: continue
            low = v if isinstance(v,str) else json.dumps(v)
            low = low.lower()
            for term in ('liguria','peffercorn'):
                if term in low:
                    hits[term].append((f, r.get('author'), r.get('thread_date'), fld, v))
print('total rows', total)
for term in ('liguria','peffercorn'):
    rows = hits[term]
    print(f'== {term}: {len(rows)} rows ==')
    auth = collections.Counter(x[1] for x in rows)
    print('authors:', dict(auth))
    for x in rows[:40]:
        print(' ', x[0], x[1], x[2], x[3], '|', x[4][:160])
# also notes-field mentions
for term in ('liguria','peffercorn'):
    n=0; ex=[]
    for f in files:
        rows=json.load(open(f))
        for r in rows:
            nt=r.get('notes') or ''
            if term in nt.lower():
                n+=1
                if len(ex)<10: ex.append((f,r.get('author'),r.get('thread_date'),nt[:200].replace('\n',' ')))
    print(f'notes {term}: {n}')
    for e in ex: print('  ',e)
# max thread_date in 2026 file
d26=json.load(open('sotd_2026_full.json'))
print('2026 rows', len(d26), 'max thread_date', max(r.get('thread_date','') for r in d26))
print('2026 thread count', len(set(r.get('thread_id') for r in d26)))
