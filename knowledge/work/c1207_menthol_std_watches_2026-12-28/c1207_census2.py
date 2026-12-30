#!/usr/bin/env python3
"""(1207) v2 — narrow follow-ups.
 (1201) bare 'Stirling menthol balm' (no 'unscented' token) in aftershave/notes.
 (1202) youarebreakingthings: all Stirling strings — does he ever spell out SDM?
 (1206) new BFCM rows since Dec 13: Brutish/Senescence/Yue/Mellon detail.
 (1203) live-feed Duchess check (st_p1-4 fetched this run).
"""
import json, glob, re

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    rows.extend(json.load(open(f)))
FIELDS = ['razor','blade','brush','soap','preshave','aftershave','fragrance','other','notes']

print("=== (1201) v2: stirling + menthol + balm, NO unscented ===")
n = 0
for r in rows:
    for k in ['aftershave','notes','other']:
        v = r.get(k)
        if not v: continue
        s = str(v)
        if re.search(r'stirling', s, re.I) and re.search(r'menthol', s, re.I) and re.search(r'balm', s, re.I) and not re.search(r'unscented', s, re.I):
            print(f"  {r.get('thread_date')} {r.get('author')}: {k}={s[:300]!r}")
            n += 1
            break
print('  total rows:', n)

print("\n=== (1202) youarebreakingthings all Stirling strings ===")
for r in rows:
    if r.get('author') != 'youarebreakingthings': continue
    hits = [f"{k}={r[k]!r}" for k in FIELDS if r.get(k) and 'stirling' in str(r[k]).lower()]
    if hits:
        print(f"  {r.get('thread_date')}: " + ' | '.join(hits))

print("\n=== (1206) new BFCM rows detail (Dec 13-20) ===")
for s in ['Brutish','Senescence','Yue','Mellon']:
    for r in rows:
        if r.get('thread_date','') < '2026-12-13': continue
        blob = ' '.join(str(r.get(k) or '') for k in FIELDS)
        if re.search(r'stirling', blob, re.I) and re.search(re.escape(s), blob, re.I):
            print(f"  {s} {r.get('thread_date')} {r.get('author')}: soap={r.get('soap')!r} as={r.get('aftershave')!r} frag={r.get('fragrance')!r} notes={(str(r.get('notes') or '')[:80])!r}")

print("\n=== (1203) live-feed Duchess products ===")
for p in range(1,5):
    d = json.load(open(f'/home/hatch/workspace/sotd/knowledge/work/c1207_menthol_std_watches_2026-12-28/watches/st_p{p}.json'))
    for prod in d['products']:
        if 'duchess' in prod['title'].lower():
            print(f"  p{p}: {prod['title']!r} handle={prod['handle']} avail={[v.get('available') for v in prod['variants']]} price={[v.get('price') for v in prod['variants']]}")
print("=== (1203) live-feed: any balm titled Duchess? (above list is exhaustive) ===")
