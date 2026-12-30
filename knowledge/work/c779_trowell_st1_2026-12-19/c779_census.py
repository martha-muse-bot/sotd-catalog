import json, glob
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
trowell=[]; st1=[]
tot=0
for f in files:
    d=json.load(open(f))
    entries = d if isinstance(d, list) else d.get('entries', d)
    for e in entries:
        tot+=1
        s=json.dumps(e).lower()
        if 'trowell' in s: trowell.append((f.split('/')[-1], e.get('thread_date'), e.get('author'), e.get('razor')))
        if 'st1' in s: st1.append((f.split('/')[-1], e.get('thread_date'), e.get('author'), e.get('brush'), e.get('razor')))
print("total rows:", tot)
print("TROWELL rows:", len(trowell))
for r in trowell: print(r)
print("ST1 rows:", len(st1))
for r in st1: print(r)
