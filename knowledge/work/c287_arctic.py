import json, glob, collections
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
hits = [r for r in rows if 'arctic august' in ' '.join(str(v) for v in r.values() if isinstance(v,str)).lower()]
print("Arctic August rows:", len(hits), "authors:", len(set(r.get('author') for r in hits)))
print("years:", collections.Counter(r.get('thread_date','')[:4] for r in hits))
print("first:", min((r.get('thread_date','') for r in hits), default=None))
for r in hits[:6]:
    print(r.get('thread_date'), r.get('author'), '|', str(r.get('notes',''))[:220].replace('\n',' '))
print("--- rows naming a creator/originator ---")
for r in hits:
    n = str(r.get('notes','')).lower()
    if 'coco' in n or 'created' in n or 'started' in n or 'mad scientist' in n:
        print(r.get('thread_date'), r.get('author'), '|', str(r.get('notes',''))[:400].replace('\n',' '))
