import json, glob, re
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
exp = [r for r in rows if r.get('author') == 'expoqeteer']
print("expoqeteer rows:", len(exp))
# full notes of the 2026-10-31 row
for r in exp:
    if r.get('thread_date','').startswith('2026-10-31'):
        print("=== FULL 2026-10-31 ROW ===")
        for k,v in r.items():
            print(f"[{k}] {v}")
# his other brush strings: distinct brushes, esp. travel/custom
import collections
brushes = collections.Counter(r.get('brush','') for r in exp if r.get('brush'))
print("\n=== distinct brush strings (top 40) ===")
for b,c in brushes.most_common(40):
    print(c, '|', b)
# notes mentioning travel / custom / RSC / maker names
for kw in ['travel','custom','RSC','maker','commission','turned','lathe']:
    hits = [r for r in exp if kw.lower() in (r.get('notes') or '').lower() or kw.lower() in (r.get('brush') or '').lower()]
    print(f"\n=== '{kw}' in notes/brush: {len(hits)} rows ===")
    for r in hits[:12]:
        print(r.get('thread_date'), '| brush:', (r.get('brush') or '')[:110], '| notes-snip:', (r.get('notes') or '')[:180].replace('\n',' '))
