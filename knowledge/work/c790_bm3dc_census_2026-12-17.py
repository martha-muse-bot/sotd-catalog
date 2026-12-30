import json, glob, re
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    d=json.load(open(f))
    rows.extend(d if isinstance(d,list) else d.get('rows',d))
out=open('/home/hatch/workspace/sotd/knowledge/work/c790_bm3dc_rows_2026-12-17.txt','w')
for pat,label in [(re.compile(r'BM3DC',re.I),'BM3DC'),
                  (re.compile(r'The Traveler',re.I),'Traveler'),
                  (re.compile(r'On the Road Again',re.I),'OnTheRoadAgain'),
                  (re.compile(r'\bRed\b',re.I),'Red-word')]:
    hits=[r for r in rows if any(isinstance(v,str) and pat.search(v) for v in r.values())]
    out.write(f"== {label}: {len(hits)} rows ==\n")
    for r in hits:
        out.write(f"{r.get('thread_date')} | {r.get('author')} | brush={r.get('brush')!r}\n")
    out.write("\n")
out.close()
print("done")
