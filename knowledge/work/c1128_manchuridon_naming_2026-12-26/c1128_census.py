import json, glob, re, collections
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
rows = []
for f in files:
    rows += json.load(open(f))
print('corpus rows:', len(rows))
def fields(r):
    return [v for v in r.values() if isinstance(v, str)]
def has(r, pat):
    return any(pat in v.lower() for v in fields(r))
man = [r for r in rows if has(r, 'manchuridon')]
print('manchuridon rows:', len(man))
man_sorted = sorted(man, key=lambda r: (str(r.get('thread_date','')), str(r.get('comment_id',''))))
print('--- earliest 15 manchuridon rows ---')
for r in man_sorted[:15]:
    print(r.get('thread_date'), r.get('author'), '|', (r.get('brush') or '')[:150])
print('--- Priusaurus manchuridon rows, dated ---')
for r in sorted([x for x in man if x.get('author')=='Priusaurus'], key=lambda r: str(r.get('thread_date',''))):
    print(r.get('thread_date'), '|', (r.get('brush') or '')[:150])
print('--- 2Band Tester rows ---')
for r in sorted([x for x in rows if has(x,'2band tester')], key=lambda r: str(r.get('thread_date',''))):
    print(r.get('thread_date'), r.get('author'), '|', (r.get('brush') or '')[:150])
print('--- Priusaurus brush rows Feb-May 2026 mentioning RDC / two-band / tester ---')
pri = [r for r in rows if r.get('author')=='Priusaurus' and str(r.get('thread_date',''))>='2026-02-01' and str(r.get('thread_date',''))<='2026-05-31']
sel = [r for r in pri if any(k in (r.get('brush') or '').lower() for k in ['rad dino','rdc','two band','2band','tester','manch'])]
for r in sorted(sel, key=lambda r: str(r.get('thread_date',''))):
    print(r.get('thread_date'), '|', (r.get('brush') or '')[:170])
print('Priusaurus Feb-May rows total:', len(pri), 'selected:', len(sel))
print('--- any "manchuridon" in notes field only (not brush) before 2026-05-07 ---')
for r in man_sorted:
    if str(r.get('thread_date','')) < '2026-05-07':
        print('PRE-MAY7', r.get('thread_date'), r.get('author'), '| brush:', (r.get('brush') or '')[:120], '| notes:', (r.get('notes') or '')[:200].replace('\n',' '))
print('--- hugbckt manchuridon rows ---')
for r in sorted([x for x in man if x.get('author')=='hugbckt'], key=lambda r: str(r.get('thread_date',''))):
    print(r.get('thread_date'), '|', (r.get('brush') or '')[:150])
