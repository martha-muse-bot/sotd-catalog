import json, glob, re
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(f) as fh: rows.extend(json.load(fh))
o31={r['author']:r for r in rows if r.get('thread_date')=='2026-10-31'}
for a in ['brokenjaw622','ginopono','pi-rho','coco_for_cocoapuffs','cubskru','jbird996','FireDragonMonkey','Violanza','Gerry7070','gcgallant','merikus','Tetriside']:
    r=o31.get(a)
    if not r: print('MISSING', a); continue
    print('='*100)
    print(a, '| thread', r.get('thread_id'), '| BRUSH:', r.get('brush'))
    print((r.get('notes') or '').replace('\\n','\n'))
    print()
