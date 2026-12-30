import json, glob, re
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
rows = []
for f in files:
    d = json.load(open(f))
    rows.extend(d if isinstance(d, list) else d.get('rows', []))
def field_strings(r):
    out = []
    for k,v in r.items():
        if k in ('notes','note'): continue
        if isinstance(v, dict):
            for vv in v.values():
                if isinstance(vv, list): out.extend(str(x) for x in vv)
                else: out.append(str(vv))
        elif isinstance(v, list):
            out.extend(str(x) for x in v)
        else:
            out.append(str(v or ''))
    return out
print('--- all 2026 rows with any field containing stirling AND word-boundary oil (excl. toilette) ---')
n=0
for r in rows:
    if str(r.get('thread_date') or '')[:4] != '2026': continue
    for s in field_strings(r):
        sl = s.lower()
        if 'stirling' in sl and re.search(r'\boil\b', sl) and 'toilette' not in sl:
            n+=1
            print(r.get('thread_date'), r.get('author'), '|', s)
print('count:', n)
print('--- 2026 rows with stirling+oil anywhere incl notes, and any field with "barbershop oil" or "campania" ---')
for r in rows:
    if str(r.get('thread_date') or '')[:4] != '2026': continue
    allv = ' | '.join(str(v) for v in r.values())
    if re.search(r'campania', allv, re.I) and 'oil' in allv.lower():
        print('CAMPANIA:', r.get('thread_date'), r.get('author'), '|', {k: r.get(k) for k in r if k!='notes'})
    if re.search(r'barbershop oil', allv, re.I):
        print('BARBERSHOP-OIL:', r.get('thread_date'), r.get('author'), '|', {k: r.get(k) for k in r if k!='notes'})
