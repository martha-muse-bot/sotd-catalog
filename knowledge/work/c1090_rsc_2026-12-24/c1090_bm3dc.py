import json, glob, re
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
def s(v):
    return v if isinstance(v, str) else ''
bm = [r for r in rows if any(re.search(r'BM3DC', s(r.get(k))) for k in ('brush','razor','soap','aftershave','fragrance','notes','bowl','preshave'))]
print("=== BM3DC anywhere:", len(bm), "===")
for r in bm:
    print(r.get('thread_date'), r.get('author'), '| brush:', r.get('brush'))
    print('  notes:', (r.get('notes') or '')[:600].replace('\n',' '))
    print()
# Greyzer 2017 RSC rows - which field?
for r in rows:
    if r.get('author') == 'Greyzer' and r.get('thread_date','').startswith('2017-08'):
        for k in ('brush','razor','soap','aftershave','fragrance','notes','bowl','preshave'):
            v = s(r.get(k))
            if re.search(r'\bRSC\b', v, re.I):
                print("Greyzer", r.get('thread_date'), "field", k, "->", v[:300])
