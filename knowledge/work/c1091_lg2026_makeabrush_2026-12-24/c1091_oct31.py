import json, glob, re
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(f) as fh: rows.extend(json.load(fh))
def flat(r):
    return ' | '.join(v for v in r.values() if isinstance(v,str))
# Oct 31 2026 rows
o31=[r for r in rows if r.get('thread_date')=='2026-10-31']
print("2026-10-31 rows:", len(o31))
pat=re.compile(r'(make|made|making|build|built|3d.print|clay|sculpt|diy|homemade|handmade|print).{0,40}brush|brush.{0,40}(make|made|making|build|built|3d.print|clay|sculpt|diy|homemade)', re.I)
hits=[r for r in o31 if pat.search(flat(r))]
print("Oct31 brush-making mentions:", len(hits))
for r in hits:
    print('---', r.get('author'), '| BRUSH:', (r.get('brush') or '')[:120])
    n=(r.get('notes') or '')
    m=re.search(r'.{0,120}(make a brush|clay|3d.print|sculpt|diy).{0,200}', n, re.I|re.S)
    print('   ', (m.group(0).replace('\n',' / ')[:320] if m else n[:200].replace('\n',' / ')))
# djundjila clay brush
dj=[r for r in rows if r.get('author')=='djundjila' and re.search(r'clay|sculpt', flat(r), re.I)]
print("djundjila clay/sculpt rows:", len(dj))
for r in dj[:12]:
    print('---', r.get('thread_date'), '| BRUSH:', (r.get('brush') or '')[:120])
    n=(r.get('notes') or '')
    m=re.search(r'.{0,100}(clay|sculpt).{0,200}', n, re.I|re.S)
    print('   ', (m.group(0).replace('\n',' / ')[:300] if m else ''))
# any row mentioning 'make a brush' challenge results/winner
res=[r for r in rows if re.search(r'make a brush', flat(r), re.I)]
print("total 'make a brush' rows:", len(res))
for r in res:
    print(r.get('thread_date'), r.get('author'), '|', (r.get('brush') or '')[:80])
