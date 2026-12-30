#!/usr/bin/env python3
"""(1070) WWBW store colourway census — the 118 store titles vs the dataset.

Store feed: wildwestbrushworks.com/products.json (live re-fetch this run;
OLD = c1101 2026-12-24 18:06 feed). Corpus: sotd_2016-2026_full.json
(242,991 rows, max 2026-12-20).

Method: WWBW-qualified brush-field rows = brush contains wild[ -]?west|wwbw
(3,214 rows per c1069). Each distinct store title gets a regex; collision
families are resolved longest-first (Amethyst Geode/Realm > Amethyst;
Monsoon Sky > Monsoon; Tux Jack > Tux; Jack (BT)/(OT) variants).
"""
import json, re, glob
from collections import Counter, defaultdict

BASE = '/home/hatch/workspace/sotd/knowledge/work/c1070_wwbw_colourways_2026-12-24'
store = json.load(open(f'{BASE}/watches/wwbw_products.json'))
prods = store['products']
print(f"store products: {len(prods)}")

# distinct titles + per-title listing stats
titles = {}
for p in prods:
    t = p['title']
    titles.setdefault(t, []).append(p)
print(f"distinct titles: {len(titles)}")
for t in sorted(titles):
    ps = titles[t]
    n_avail = sum(1 for p in ps if any(v.get('available') for v in p.get('variants', [])))
    created = sorted(p['created_at'][:10] for p in ps)
    print(f"  {t!r}: listings={len(ps)} avail={n_avail} created={created}")

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print(f"\ntotal rows: {len(rows)}")

WW = re.compile(r'wild[\s\-]?west|wwbw', re.I)
wwb = [r for r in rows if r.get('brush') and WW.search(r['brush'])]
print(f"WWBW brush-field rows: {len(wwb)}")

def flex(s):
    """word-boundary regex allowing space/hyphen between words, case-insensitive."""
    parts = [re.escape(w) for w in s.split()]
    return re.compile(r'\b' + r'[\s\-]+'.join(parts) + r'\b', re.I)

# title -> match regex on the brush string (base name; blemish suffix stripped)
def title_regex(t):
    base = re.sub(r'\s*\(Blemish\)\s*$', '', t)
    if base in ('Jack (BT)', 'Jack (OT)'):
        suf = 'bt' if 'BT' in base else 'ot'
        return re.compile(r'\bjack\b.*\b' + suf + r'\b|\b' + suf + r'\b.*\bjack\b', re.I)
    if base in ('Tux Jack (BT)', 'Tux Jack (OT)'):
        suf = 'bt' if 'BT' in base else 'ot'
        return re.compile(r'\btux[\s\-]+jack\b.*\b' + suf + r'\b|\b' + suf + r'\b.*\btux[\s\-]+jack\b', re.I)
    if base == '8 bit':
        return re.compile(r'\b8[\s\-]?bit\b', re.I)
    if base == '16 bit':
        return re.compile(r'\b16[\s\-]?bit\b', re.I)
    if base == '1776':
        return re.compile(r'\b1776\b')
    if base == 'LVR':
        return re.compile(r'\blvr\b', re.I)
    if base == 'CuAu':
        return re.compile(r'\bcuau\b', re.I)
    if base == 'PBJ':
        return re.compile(r'\bpbj\b', re.I)
    return flex(base)

# collision families: longer titles claim their rows first
FAMILIES = [
    ['Amethyst Geode', 'Amethyst Realm', 'Amethyst'],
    ['Monsoon Sky', 'Monsoon'],
    ['Tux Jack (BT)', 'Tux Jack (OT)', 'Tux'],
    ['Jack (BT)', 'Jack (OT)'],
    ['Bronze Spring', 'Bronze Age'],
    ['Pink Marble', 'Pacific Marble'],
    ['Blue Crush', 'Blue Galaxy', 'Blue Lagoon'],
]
claimed = {}  # row id -> title that claimed it (longest-first within family)
fam_members = set(t for fam in FAMILIES for t in fam)

regexes = {t: title_regex(t) for t in titles}
raw_hits = defaultdict(list)
for r in wwb:
    b = r['brush']
    for t, pat in regexes.items():
        if pat.search(b):
            raw_hits[t].append(r)

# specific (longest-first) counts within families
spec_hits = defaultdict(list)
for r in wwb:
    b = r['brush']
    matched = [t for t, pat in regexes.items() if pat.search(b)]
    if not matched:
        continue
    # within each family, keep only the longest matching member
    drop = set()
    for fam in FAMILIES:
        present = [t for t in fam if t in matched]
        if len(present) > 1:
            # longest title wins; ties (Jack BT vs OT) keep both if both match
            longest = max(len(t) for t in present)
            for t in present:
                if len(t) < longest:
                    drop.add(t)
    for t in matched:
        if t not in drop:
            spec_hits[t].append(r)

print("\n== per-title census (WWBW-qualified brush rows) ==")
print(f"{'title':28s} {'raw':>5s} {'spec':>5s} {'authors':>7s}  first -> last")
zero = []
for t in sorted(titles, key=lambda x: -len(spec_hits.get(x, []))):
    rs = spec_hits.get(t, [])
    authors = len(set(r.get('author', '') for r in rs))
    dates = sorted(r.get('thread_date', '') for r in rs if r.get('thread_date'))
    span = f"{dates[0]} -> {dates[-1]}" if dates else "-"
    flag = ""
    if len(rs) != len(raw_hits.get(t, [])):
        flag = f"  (raw {len(raw_hits[t])})"
    print(f"{t:28s} {len(raw_hits.get(t, [])):5d} {len(rs):5d} {authors:7d}  {span}{flag}")
    if not rs:
        zero.append(t)

print(f"\n== ZERO WWBW-qualified rows: {len(zero)} titles ==")
for t in zero:
    ps = titles[t]
    created = sorted(p['created_at'][:10] for p in ps)
    print(f"  {t!r} listings={len(ps)} created={created}")

# For zero titles: do they appear anywhere else in the corpus (brush field,
# any field) — collision check.
print("\n== zero titles: corpus-wide presence (any field / brush field) ==")
for t in zero:
    pat = regexes[t]
    any_rows = [r for r in rows if any(isinstance(r.get(f), str) and pat.search(r[f])
                for f in ('brush','soap','aftershave','razor','blade','fragrance','other','notes'))]
    brush_rows = [r for r in rows if r.get('brush') and pat.search(r['brush'])]
    print(f"  {t!r}: any-field={len(any_rows)} brush-field={len(brush_rows)}")
    for r in any_rows[:3]:
        print(f"      {r.get('thread_date')} {r.get('author')}: brush={r.get('brush')!r} soap={r.get('soap')!r}")

# new-2026 drops: titles whose earliest listing was created in 2026
print("\n== 2026-created titles (earliest listing) ==")
for t in sorted(titles):
    created = sorted(p['created_at'][:10] for p in titles[t])
    if created[0] >= '2026-01-01':
        rs = spec_hits.get(t, [])
        print(f"  {t!r}: created {created} listings={len(titles[t])} wwbw-rows={len(rs)}")

# rows with NO store title at all — what colourways do posters name that the
# store doesn't list (dataset-only colourways)?
print("\n== WWBW rows matching NO store title ==")
no_title = [r for r in wwb if not any(pat.search(r['brush']) for pat in regexes.values())]
print(f"  {len(no_title)} rows")
print("  distinct strings (top 30):")
for s, c in Counter(r['brush'] for r in no_title).most_common(30):
    print(f"    {c:4d}  {s!r}")

json.dump({t: len(spec_hits.get(t, [])) for t in titles},
          open(f'{BASE}/c1070_title_counts.json', 'w'), indent=1, sort_keys=True)
json.dump(zero, open(f'{BASE}/c1070_zero_titles.json', 'w'), indent=1)
