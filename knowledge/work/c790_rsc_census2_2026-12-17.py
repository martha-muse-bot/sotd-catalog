import json, glob, re
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    d=json.load(open(f))
    rows.extend(d if isinstance(d,list) else d.get('rows',d))
out=open('/home/hatch/workspace/sotd/knowledge/work/c790_rsc_rows_2026-12-17.txt','w')
pat=re.compile(r'\bRSC\b', re.I)
hits=[r for r in rows if any(isinstance(v,str) and pat.search(v) for v in r.values())]
out.write(f"total rows: {len(rows)}\nRSC rows: {len(hits)}\n\n")
for r in hits:
    out.write(json.dumps(r, ensure_ascii=False, indent=1)+"\n---\n")
# expoqeteer rows mentioning travel brushes / RSC / traveler
ex=[r for r in rows if str(r.get('author','')).lower()=='expoqeteer']
out.write(f"\nexpoqeteer rows: {len(ex)}\n")
trav=re.compile(r'traveler|road again|rsc', re.I)
for r in ex:
    if any(isinstance(v,str) and trav.search(v) for v in r.values()):
        out.write(json.dumps(r, ensure_ascii=False, indent=1)+"\n---\n")
out.close()
print("done", len(hits), len(ex))
