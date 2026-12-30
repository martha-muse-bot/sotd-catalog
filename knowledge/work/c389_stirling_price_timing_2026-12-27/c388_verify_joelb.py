import json, glob, re
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
rows = []
for f in files:
    d = json.load(open(f))
    rows.extend(d if isinstance(d, list) else d.get('rows', []))
print('--- JoelB 2026-10-19 full row ---')
for r in rows:
    if r.get('author')=='JoelB' and str(r.get('thread_date') or '')=='2026-10-19':
        print(json.dumps(r, ensure_ascii=False, indent=1)[:2000])
print('--- any 2026-05-17 Island Man rows (any field) ---')
for r in rows:
    if str(r.get('thread_date') or '')=='2026-05-17' and 'island man' in ' | '.join(str(v) for v in r.values()).lower():
        print(json.dumps({k: r.get(k) for k in r if k!='notes'}, ensure_ascii=False)[:800])
print('--- 2026 notes-field mentions of stirling+oil ---')
for r in rows:
    if str(r.get('thread_date') or '')[:4]!='2026': continue
    note = str(r.get('notes') or '')
    if 'stirling' in note.lower() and re.search(r'\boil\b', note.lower()):
        print(r.get('thread_date'), r.get('author'), '|', note[:300].replace('\n',' '))
print('--- all "Island Man" field rows, all years ---')
for r in rows:
    for k,v in r.items():
        if k in ('notes','note'): continue
        if 'island man' in str(v or '').lower():
            print(r.get('thread_date'), r.get('author'), '|', k, '=', str(v)[:120])
            break
