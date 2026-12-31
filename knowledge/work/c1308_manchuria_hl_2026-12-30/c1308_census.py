import json, glob, re
hits=[]
total=0
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*.json'))+sorted(glob.glob('/home/hatch/workspace/sotd/matched_*.json')):
    try: d=json.load(open(f))
    except Exception as e: print(f,'ERR',e); continue
    items=d if isinstance(d,list) else d.get('posts',d.get('rows',[]))
    for r in items:
        total+=1
        brush=(r.get('brush') or '')
        if 'arno' in brush.lower() and re.search(r'manchuri|manzhouli|mulan', brush, re.I):
            hits.append((f.split('/')[-1], r.get('author'), r.get('thread_date'), brush))
print('rows scanned:', total, '| ARNO+Manchuria/Manzhouli/Mulan brush hits:', len(hits))
for h in hits: print(h)
