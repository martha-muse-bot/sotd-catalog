#!/usr/bin/env python3
"""(1069) WWBW knot-menu vs dataset census + (1071) FredBikes9876 SHD question.
Maker knot menu (Field Guide to Knots, wildwestbrushworks.com, established 2026-12-23):
  Badger: Sweet Spot Xtra Dense, Silvertip, 2-Band Badger Bulb
  Synthetic: Adobe, Boss, Bullseye, Cashmere, Panda, Plissoft, Timberwolf, Tuxedo
Corpus: sotd_2016-2026_full.json (242,991 rows, max 2026-12-20)."""
import json, re, glob
from collections import Counter, defaultdict

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print(f"total rows: {len(rows)}")

WW = re.compile(r'wild[\s\-]?west|wwbw', re.I)
wwb = [r for r in rows if r.get('brush') and WW.search(r['brush'])]
print(f"WWBW brush-field rows: {len(wwb)}")

KNOTS = {
 'sweet spot': re.compile(r'sweet[\s\-]?spot', re.I),
 'silvertip': re.compile(r'silvertip|silver[\s\-]?tip', re.I),
 '2-band': re.compile(r'2[\s\-]?band|two[\s\-]?band', re.I),
 'adobe': re.compile(r'\badobe\b', re.I),
 'boss': re.compile(r'\bboss\b', re.I),
 'bullseye': re.compile(r'bullseye|bull[\s\-]?eye', re.I),
 'cashmere': re.compile(r'cashmere', re.I),
 'panda': re.compile(r'\bpanda\b', re.I),
 'plissoft': re.compile(r'plissoft|pli[\s\-]?soft', re.I),
 'timberwolf': re.compile(r'timberwolf|timber[\s\-]?wolf', re.I),
 'tuxedo': re.compile(r'tuxedo', re.I),
 'shd': re.compile(r'\bshd\b', re.I),
 'badger': re.compile(r'badger', re.I),
 'boar': re.compile(r'\bboar\b', re.I),
 'synthetic': re.compile(r'synth', re.I),
 'fan': re.compile(r'\bfan\b', re.I),
 'bulb': re.compile(r'\bbulb\b', re.I),
 'finest': re.compile(r'finest', re.I),
 'best badger': re.compile(r'best badger', re.I),
 'super badger': re.compile(r'super badger', re.I),
 'gel': re.compile(r'\bgel\b', re.I),
 '2band-bulb': re.compile(r'2[\s\-]?band.*bulb|bulb.*2[\s\-]?band', re.I),
}
counts = Counter(); per_knot = defaultdict(list)
no_knot = []
for r in wwb:
    b = r['brush']
    hit = False
    for k, pat in KNOTS.items():
        if pat.search(b):
            counts[k] += 1
            per_knot[k].append(r)
            hit = True
    if not hit:
        no_knot.append(r)
print("\n== knot-token counts among WWBW brush rows ==")
for k, c in counts.most_common():
    print(f"  {k}: {c}")

print(f"\n== rows with NO knot token: {len(no_knot)}")
print("  distinct strings (top 25):")
for s, c in Counter(r['brush'] for r in no_knot).most_common(25):
    print(f"    {c}x {s!r}")

print("\n== per-menu-knot detail ==")
for k in ['sweet spot','silvertip','2-band','adobe','boss','bullseye','cashmere','panda','plissoft','timberwolf','tuxedo','shd']:
    rs = per_knot.get(k, [])
    if not rs:
        print(f"  {k}: ZERO rows")
        continue
    auth = Counter(r['author'] for r in rs)
    yrs = sorted(set(r['thread_date'][:4] for r in rs))
    print(f"  {k}: {len(rs)} rows, {len(auth)} authors {dict(auth)}, years {yrs}")
    for s, c in Counter(r['brush'] for r in rs).most_common(8):
        print(f"      {c}x {s!r}")

print("\n== all distinct WWBW brush strings (sorted by count) ==")
for s, c in Counter(r['brush'] for r in wwb).most_common(60):
    print(f"  {c}x {s!r}")

# (1071) FredBikes9876
print("\n== (1071) FredBikes9876: all his WWBW rows ==")
fred = [r for r in wwb if r['author'] == 'FredBikes9876']
print(f"  {len(fred)} rows")
for r in sorted(fred, key=lambda x: x['thread_date']):
    print(f"  {r['thread_date']} brush={r['brush']!r}")
print("\n== FredBikes9876: his notes mentioning SHD / Sweet Spot / Maggard (any field) ==")
for r in rows:
    if r['author'] != 'FredBikes9876':
        continue
    blob = ' '.join(str(r.get(f) or '') for f in ('brush','notes','other','soap','razor'))
    if re.search(r'\bshd\b|sweet spot|maggard', blob, re.I):
        print(f"  {r['thread_date']} brush={r.get('brush')!r}")
        n = (r.get('notes') or '')
        for line in n.split('\n'):
            if re.search(r'shd|sweet spot|maggard|knot', line, re.I):
                print(f"      NOTE: {line.strip()[:300]}")
print("\n== corpus-wide 'sweet spot' brush rows (any maker) ==")
ss = [r for r in rows if r.get('brush') and re.search(r'sweet[\s\-]?spot', r['brush'], re.I)]
print(f"  {len(ss)} rows, authors {dict(Counter(r['author'] for r in ss))}")
for s, c in Counter(r['brush'] for r in ss).most_common(20):
    print(f"    {c}x {s!r}")
print("\n== corpus-wide 'SHD' brush rows (any maker), top strings ==")
shd = [r for r in rows if r.get('brush') and re.search(r'\bshd\b', r['brush'], re.I)]
print(f"  {len(shd)} rows")
for s, c in Counter(r['brush'] for r in shd).most_common(25):
    print(f"    {c}x {s!r}")
print("\n== WWBW rows mentioning a size (mm) ==")
sz = Counter()
for r in wwb:
    m = re.findall(r'(\d{2})\s?mm', r['brush'] or '')
    for x in m: sz[x] += 1
print(f"  {dict(sz)}")
