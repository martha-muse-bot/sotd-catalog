import json, glob, re
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(f) as fh: rows.extend(json.load(fh))
r=[x for x in rows if x.get('author')=='djundjila' and x.get('thread_date')=='2021-06-21'][0]
print(r.get('notes'))
print('='*80)
# coco Pure Bliss / Kodiak rows
for x in rows:
    if x.get('author')=='coco_for_cocoapuffs' and ('pure bliss' in (x.get('brush') or '').lower() or 'kodiak' in (x.get('brush') or '').lower()):
        print(x.get('thread_date'), '|', x.get('brush'))
