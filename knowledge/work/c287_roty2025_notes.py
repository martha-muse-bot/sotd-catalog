import json, glob
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
for r in rows:
    if (r.get('author')=='rocketk455' and r.get('thread_date')=='2026-11-01') or \
       (r.get('author')=='FredBikes9876' and r.get('thread_date')=='2026-11-12'):
        print("="*100)
        print(json.dumps(r, indent=1, ensure_ascii=False))
print("="*100)
print("--- coco_for_cocoapuffs rows mentioning Summer Break / ROTY / rookie ---")
for r in rows:
    if r.get('author')=='coco_for_cocoapuffs':
        blob = ' '.join(str(v) for v in r.values() if isinstance(v,str))
        if 'summer break' in blob.lower() or 'roty' in blob.lower() or 'rookie' in blob.lower():
            print(json.dumps({k:r.get(k,'') for k in ('thread_date','soap','aftershave','fragrance','notes')}, ensure_ascii=False)[:3000])
            print('-'*80)
print("--- any row mentioning coco_for_cocoapuffs in notes ---")
n=0
for r in rows:
    if 'coco_for_cocoapuffs' in str(r.get('notes','')):
        n+=1
        print(json.dumps({k:r.get(k,'') for k in ('thread_date','author','soap','notes')}, ensure_ascii=False)[:2000])
        print('-'*80)
print("count:", n)
