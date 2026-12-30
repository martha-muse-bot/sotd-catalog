import json, glob
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print("--- rows mentioning 'coco_for_cocoapuffs' in notes (not by coco) ---")
n=0
for r in rows:
    if r.get('author')!='coco_for_cocoapuffs' and 'coco_for_cocoapuffs' in str(r.get('notes','')):
        n+=1
        print(r.get('thread_date'), r.get('author'), '|', str(r.get('notes',''))[:500].replace('\n',' '))
        print('---')
print("count:", n)
print("--- rocketk455 rows >= 2025-06-29 mentioning roty/coco/raspberry/custom ---")
for r in rows:
    if r.get('author')=='rocketk455' and r.get('thread_date','')>='2025-06-29':
        blob=' '.join(str(v) for v in r.values() if isinstance(v,str)).lower()
        if any(k in blob for k in ('roty','rookie','coco','raspberry','custom')):
            print(r.get('thread_date'), '|', r.get('soap'), '|', str(r.get('notes',''))[:600].replace('\n',' '))
            print('---')
print("--- coco rows >= 2025-06-29 mentioning custom scent / my soap / rocketk455 ---")
for r in rows:
    if r.get('author')=='coco_for_cocoapuffs' and r.get('thread_date','')>='2025-06-29':
        blob=' '.join(str(v) for v in r.values() if isinstance(v,str)).lower()
        if any(k in blob for k in ('custom','rocketk455','my soap','scent i chose','chose')):
            print(r.get('thread_date'), '|', r.get('soap'), '|', str(r.get('notes',''))[:600].replace('\n',' '))
            print('---')
print("--- FredBikes9876 rows mentioning 'coco' anywhere ---")
for r in rows:
    if r.get('author')=='FredBikes9876' and 'coco' in ' '.join(str(v) for v in r.values() if isinstance(v,str)).lower():
        print(r.get('thread_date'), '|', str(r.get('notes',''))[:400].replace('\n',' '))
