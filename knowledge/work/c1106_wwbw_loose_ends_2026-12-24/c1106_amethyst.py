import json, glob, re
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print('rows loaded', len(rows), 'max date', max(str(r.get('thread_date','')) for r in rows))
am = [r for r in rows if 'amethyst' in json.dumps(r).lower() and str(r.get('author','')).lower()=='tim33z']
print('tim33z amethyst rows:', len(am))
for r in am[:4]:
    print(json.dumps(r, ensure_ascii=False)[:700]); print('---')
links = set()
for r in am:
    for m in re.findall(r'https?://[^\s"\'\\]+', json.dumps(r)):
        links.add(m)
print('LINKS:', links if links else 'none')
# also: any 'amethyst water' rows by other authors?
aw = [r for r in rows if 'amethyst water' in json.dumps(r).lower()]
print('amethyst water rows (any author):', len(aw), 'authors:', sorted(set(str(r.get('author')) for r in aw)))
# TFS 75th/80th AS watches (471)/(479): aftershave field TFS + 75th/80th
for pat in ['75th', '80th']:
    hits = [r for r in rows if pat in str(r.get('aftershave','')) and 'tfs' in str(r.get('aftershave','')).lower()]
    print(f'TFS {pat} aftershave-field rows:', len(hits))
    for r in hits: print('  ', r.get('thread_date'), r.get('author'), r.get('aftershave'))
