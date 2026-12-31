#!/usr/bin/env python3
"""(1269) Warhammer family census — dataset side.

Greps all sotd_*_full.json brush fields for 'warhammer' (case-insensitive):
per distinct raw string: rows, authors, year range, first/last dates.
Also: bare 'warhammer' vs colourway-qualified strings; which feed
colourways are attested, which are not; multi-owner rule per colourway.
"""
import json, glob, re, collections

files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
print(f'{len(files)} dataset files')
rows = collections.defaultdict(list)  # raw string (lower) -> list of (year, author, date, field)
for f in files:
    try:
        d = json.load(open(f))
    except Exception as e:
        print('load fail', f, e); continue
    posts = d if isinstance(d, list) else d.get('posts', d.get('comments', []))
    for p in posts:
        if not isinstance(p, dict):
            continue
        author = p.get('author') or p.get('user') or '?'
        date = str(p.get('thread_date') or p.get('date') or '')
        year = date[:4]
        for field in ('brush', 'brushes', 'Brush'):
            v = p.get(field)
            if not v:
                continue
            if isinstance(v, list):
                vals = [str(x) for x in v]
            else:
                vals = [str(v)]
            for s in vals:
                if 'warhammer' in s.lower():
                    rows[s.strip().lower()].append((year, author, date, field))
print(f'distinct raw Warhammer strings: {len(rows)}')
total = sum(len(v) for v in rows.values())
print(f'total Warhammer brush rows: {total}')
out = []
for s, hits in sorted(rows.items(), key=lambda kv: -len(kv[1])):
    authors = sorted(set(h[1] for h in hits))
    years = sorted(set(h[0] for h in hits))
    out.append({'string': s, 'rows': len(hits), 'authors': authors,
                'years': years, 'first': min(h[2] for h in hits), 'last': max(h[2] for h in hits)})
    print(f"{len(hits):4d} rows | {len(authors):2d} authors {authors[:6]}{'...' if len(authors)>6 else ''} | years {years} | {s!r} | first {out[-1]['first'][:10]} last {out[-1]['last'][:10]}")
json.dump(out, open('/home/hatch/workspace/sotd/knowledge/work/c1270_warhammer_census_2026-12-29/c1270_warhammer_dataset.json', 'w'), indent=1)
# colourway attestation vs feed
feed_cw = ['black general', 'defender', 'chinese red', 'olive', 'desert ironwood',
           'passion', 'halloween', 'chinese lacquer', 'frosted', 'classic black',
           'ivory white', 'dusk', 'bingo', 'fortress', 'exceed']
print('\nfeed colourway attestation in dataset strings:')
for cw in feed_cw:
    hits = [o for o in out if cw in o['string']]
    n = sum(o['rows'] for o in hits)
    na = len(set(a for o in hits for a in o['authors']))
    print(f'  {cw!r}: {n} rows, {na} authors, strings: {[o["string"] for o in hits]}')
bare = [o for o in out if o['string'].strip() in ('warhammer', 'oumo warhammer', 'oumo - warhammer', 'warhammer handle')]
print(f'\nbare-Warhammer strings: {[(o["string"], o["rows"], len(o["authors"])) for o in bare]}')
