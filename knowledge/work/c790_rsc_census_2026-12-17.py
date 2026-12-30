import json, glob, re
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    d=json.load(open(f))
    rows.extend(d if isinstance(d,list) else d.get('rows',d))
print("total rows:", len(rows))
# find RSC rows (case-insensitive, word-boundary)
pat=re.compile(r'\bRSC\b', re.I)
hits=[r for r in rows if any(isinstance(v,str) and pat.search(v) for v in r.values())]
print("RSC rows:", len(hits))
for r in hits:
    print(json.dumps(r, ensure_ascii=False)[:1200])
    print('---')
# expoqeteer rows
ex=[r for r in rows if str(r.get('author','')).lower()=='expoqeteer']
print("expoqeteer rows:", len(ex))
for r in ex:
    print(json.dumps(r, ensure_ascii=False)[:1000])
    print('---')
