import json, glob, re
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(f) as fh: rows.extend(json.load(fh))
o31={r['author']:r for r in rows if r.get('thread_date')=='2026-10-31'}
for a in ['Confident_Media_4304','Impressive_Donut114','jwoods23','loudmusicboy','pilgrim32','rodjak','snoo-ting','throwa-waaaay','yamad','chronnoisseur42O','tsrblke','tomorrows_LG_today','arcaderehab']:
    r=o31.get(a)
    if not r: print('MISSING', a); continue
    print('='*100)
    print(a, '| BRUSH:', r.get('brush'))
    print((r.get('notes') or '').replace('\\n','\n'))
    print()
