import json, glob, re
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
pat = re.compile(r'\bst1\b', re.I)
trowell=[]; st1=[]
tot=0
for f in files:
    d=json.load(open(f))
    entries = d if isinstance(d, list) else d.get('entries', d)
    for e in entries:
        tot+=1
        s=json.dumps(e)
        if 'trowell' in s.lower(): trowell.append((f.split('/')[-1], e.get('thread_date'), e.get('author'), e.get('razor'), e.get('blade')))
        if pat.search(s): st1.append((f.split('/')[-1], e.get('thread_date'), e.get('author'), e.get('razor'), e.get('brush')))
print("total rows:", tot)
print("TROWELL rows:", len(trowell))
for r in trowell: print(" T:", r)
print("word-boundary ST1 rows:", len(st1))
for r in st1: print(" S:", r)
