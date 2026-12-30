#!/usr/bin/env python3
"""(1030) part 3: cleaned B14 pour census.
Fixes: HTML entities decoded, markdown links -> bracket text, inventory-dump
rows excluded, variant spellings merged, Dogwood-handle rows classified."""
import json, glob, re, collections, html

DG = re.compile(r'declaration|\bDG\b|jefferson|jeffington|jeffo|washington|chat', re.I)
B14 = re.compile(r'\bB14\b')
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    data = json.load(open(f))
    entries = data if isinstance(data, list) else data.get('entries', data.get('posts', []))
    for e in entries:
        b = html.unescape(e.get('brush') or '')
        if B14.search(b) and DG.search(b):
            rows.append((e.get('thread_date') or '', e.get('author') or '', b))

# exclude multi-brush inventory dumps (contain 'Post:' / pipe-separated den lists)
excluded = [r for r in rows if 'Post:' in r[2] or r[2].count('|') >= 5]
rows = [r for r in rows if r not in excluded]
print(f"excluded inventory-dump rows: {len(excluded)}")
for d, a, b in excluded:
    print(f"  {d} u/{a} | {b[:160]!r}...")

def clean(b):
    # markdown links -> bracket text
    b = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', b)
    return b

def pour_of(b):
    s = clean(b)
    low = s.lower()
    # order matters: most specific first
    if 'mammoth yellow label' in low or 'hom yellow label' in low or 'yellow label' in low:
        return 'Mammoth Yellow Label'
    if 'artisan' in low or re.search(r"\bartist'?s choice\b", low) or re.search(r'\bAC\b', s):
        return "Artisan's Choice"
    if 'know it all' in low or 'knot it all' in low:
        return 'Know It All'
    if 'nebula' in low: return 'Nebula'
    if 'randy watson' in low: return 'Randy Watson'
    if 'envy' in low: return 'Envy'
    if 'blood of kings' in low or re.search(r'\bbok\b', low) or 'groom bok' in low: return 'Blood of Kings'
    if 'unicorn ivory' in low: return 'Unicorn Ivory'
    if 'troll toll' in low: return 'Troll Toll'
    if 'battery' in low: return 'Battery'
    if 'arctic sun' in low: return 'Arctic Sun'
    if 'ambition' in low: return 'Ambition'
    if 'vast' in low: return 'Vast(er)'
    if 'illusive' in low: return 'Illusive'
    if 'roil' in low: return 'Roil'
    if 'magic hour' in low: return 'Magic Hour'
    if 'merman' in low: return 'Merman'
    if 'cold' in low and 'cold 2' not in low: return 'Cold'
    if 'wwbw' in low: return 'WWBW (?)'
    if 'dogwood' in low: return '(handle-only: Dogwood, no pour)'
    # generic handle-only: strip brand/batch/handle/size/knot words
    t = re.sub(r'''(?ix) declaration\s+grooming | declaration | \bDG\b | \bB14\b |
        \d+mm | jefferson | jeffington | jeffo | washington | chat'?s?\s+choice | \bchat\b |
        badger | knot | brush | fan | bulb | \#SHD | \$SHD | \bSHD\b | ["“”'’] | \(.*?\) | \[.*?\] | -+ | , | \s+''', ' ', s)
    t = re.sub(r'\s+', ' ', t).strip(' -|')
    return '(handle-only, no pour)' if not t else t

pours = collections.Counter()
pa = collections.defaultdict(collections.Counter)
ph = collections.defaultdict(collections.Counter)
HANDLE = re.compile(r'(?i)\b(jefferson|jeffington|jeffo|washington|chat\'?s choice|chat)\b')
for d, a, b in rows:
    p = pour_of(b)
    pours[p] += 1
    pa[p][a] += 1
    m = HANDLE.search(b)
    ph[p][m.group(1).lower() if m else '(dogwood/other)'] += 1

print()
print("=== CLEANED pour table (rows | authors | handles) ===")
for p, c in pours.most_common():
    print(f"  {c:4d}  {len(pa[p]):2d} authors  {p!r}  {dict(ph[p])}")
print(f"  TOTAL {sum(pours.values())} rows, {len({a for _, a, _ in rows})} authors")

print()
print("=== pour x author (multi-author pours) ===")
for p, c in pours.most_common():
    if len(pa[p]) >= 2:
        print(f"  {p!r}: {dict(pa[p].most_common())}")

print()
print("=== single-author pours with raw strings ===")
for p, c in pours.most_common():
    if len(pa[p]) == 1:
        ss = sorted({b for _, _, b in rows if pour_of(b) == p})
        print(f"  {p!r} ({c} rows, {list(pa[p])[0]}):")
        for s in ss:
            print(f"      {s!r}")

print()
print("=== handle-only rows (no pour) by author ===")
ho = [(d, a, b) for d, a, b in rows if pour_of(b).startswith('(handle-only')]
print(f"count: {len(ho)}; authors: {dict(collections.Counter(a for _, a, _ in ho))}")
