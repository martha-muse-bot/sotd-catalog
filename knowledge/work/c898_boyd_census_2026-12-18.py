import json, re, collections, glob
allrows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    allrows.extend(json.load(open(f)))
# SBS Boyd brush rows
hits = [r for r in allrows if re.search(r'\bboyd\b', r.get('brush') or '', re.I) and re.search(r'summer break|sbs', (r.get('brush') or '') + ' ' + (r.get('notes') or ''), re.I)]
print('SBS Boyd brush rows:', len(hits), 'authors:', sorted(set(r.get('author','') for r in hits)))
for r in hits[:8]:
    print(' ', r.get('thread_date'), r.get('author'), '|', (r.get('brush') or '')[:130])
# any Boyd brush rows at all
allb = [r for r in allrows if re.search(r'\bboyd\b', r.get('brush') or '', re.I)]
print('all Boyd brush rows:', len(allb), 'authors:', sorted(set(r.get('author','') for r in allb)))
for r in allb:
    if r not in hits:
        print('  NON-SBS:', r.get('thread_date'), r.get('author'), '|', (r.get('brush') or '')[:130])
