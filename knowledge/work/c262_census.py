import json, glob, re
from collections import Counter
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows += json.load(open(f))
print("corpus rows:", len(rows), "max date:", max(r.get('thread_date','') for r in rows))
FIELDS = ['soap','aftershave','blade','razor','fragrance','brush','other']
def field_hit(r, pat):
    return [k for k in FIELDS if pat in (str(r.get(k) or '')).lower()]
# (228) Relic / Norse Viking
for pat in ['relic soap','relic soaps','norse viking','halliday']:
    hits = [r for r in rows if any(pat in (str(r.get(k) or '')).lower() for k in FIELDS)]
    print(f"(228) {pat!r}: {len(hits)} field hits")
# Speick stick census
stick = [r for r in rows if any('speick' in (str(r.get(k) or '')).lower() and 'stick' in (str(r.get(k) or '')).lower() for k in FIELDS)]
print("speick+stick field rows:", len(stick))
print(" by year:", dict(sorted(Counter(r.get('thread_date','')[:4] for r in stick).items())))
print(" by author top:", Counter(r.get('author') for r in stick).most_common(5))
# vegan/tallow mentions in stick rows' notes
veg = [r for r in stick if 'vegan' in (str(r.get('notes') or '')).lower()]
tal = [r for r in stick if 'tallow' in (str(r.get('notes') or '')).lower()]
print("stick rows w/ 'vegan' in notes:", len(veg), "| w/ 'tallow':", len(tal))
for r in veg[:5]: print("  VEGAN:", r.get('thread_date'), r.get('author'), (str(r.get('notes') or ''))[:160].replace('\n',' '))
# (264) TBS Dublin Rose rows
tbs = [r for r in rows if any('black stuff' in (str(r.get(k) or '')).lower() for k in FIELDS)]
print("TBS field rows:", len(tbs), "| Dublin Rose:", len([r for r in tbs if 'dublin rose' in ' '.join((str(r.get(k) or '')) for k in FIELDS).lower()]))
print("TBS by year:", dict(sorted(Counter(r.get('thread_date','')[:4] for r in tbs).items())))
# notes-mining slice >= 2026-11-20
pats = ['formerly','used to be','rebrand','now called','aka','same as','bought out','closed','discontinued','renamed','former name','previously']
new = [r for r in rows if (r.get('thread_date') or '') >= '2026-11-20']
print("slice >=2026-11-20 rows:", len(new))
hits = [r for r in new if any(p in (str(r.get('notes') or '')).lower() for p in pats)]
print("pattern hits:", len(hits))
for r in hits: print("  HIT:", r.get('thread_date'), r.get('author'), (str(r.get('notes') or ''))[:200].replace('\n',' '))
