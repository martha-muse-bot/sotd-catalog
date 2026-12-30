#!/usr/bin/env python3
"""(1030) Full DG B14 pour census by author.
Brush-field rows with B14 + a DG token (declaration|DG|jefferson|jeffington|
jeffo|washington|chat) across sotd_2016-2026_full.json.
Pour extraction: strip brand/batch/handle/size/descriptor tokens, normalize
the remainder. Also checks (1027) B17 Magic Hour second attestation and
(1019) any B19 strings."""
import json, glob, re, collections

DG = re.compile(r'declaration|\bDG\b|jefferson|jeffington|jeffo|washington|chat', re.I)
B14 = re.compile(r'\bB14\b')
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    data = json.load(open(f))
    entries = data if isinstance(data, list) else data.get('entries', data.get('posts', []))
    for e in entries:
        b = e.get('brush') or ''
        if B14.search(b) and DG.search(b):
            rows.append((e.get('thread_date') or '', e.get('author') or '', b, e.get('soap') or '', e.get('aftershave') or ''))

print(f"DG B14 brush rows: {len(rows)}")
authors = collections.Counter(a for _, a, _, _, _ in rows)
print(f"authors: {len(authors)}")
print("top authors:", authors.most_common(15))

HANDLE = re.compile(r'(?i)\b(jefferson|jeffington|jeffo|washington|chat\'?s choice|chat|bishop|jeff)\b')
STRIP = re.compile(r'''(?ix)
    declaration\s+grooming | declaration | \bDG\b | \bB14\b |
    \d+mm | 28\s*mm | 26\s*mm | 24\s*mm |
    jefferson | jeffington | jeffo | washington | chat'?s?\s+choice | \bchat\b |
    badger | knot | brush | fan | bulb | \#SHD | \$SHD | \bSHD\b |
    ["“”'’] | &quot; | \(.*?\) | \[.*?\] | -+ | , | \s+''')

def pour_of(b):
    s = STRIP.sub(' ', b)
    s = re.sub(r'\s+', ' ', s).strip(' -|')
    # collapse "artisan s choice" style apostrophe loss
    s = re.sub(r"(?i)\bartisan'?s choice\b", "Artisan's Choice", s)
    s = re.sub(r"(?i)\bknow it all\b", "Know It All", s)
    s = re.sub(r"(?i)\bblood of kings\b", "Blood of Kings", s)
    s = re.sub(r"(?i)\bunicorn ivory\b", "Unicorn Ivory", s)
    s = re.sub(r"(?i)\barctic sun\b", "Arctic Sun", s)
    s = re.sub(r"(?i)\btroll toll\b", "Troll Toll", s)
    s = re.sub(r"(?i)\bmagic hour\b", "Magic Hour", s)
    return s or '(bare)'

pours = collections.Counter()
pour_authors = collections.defaultdict(collections.Counter)
pour_handles = collections.defaultdict(collections.Counter)
bare_rows = []
for d, a, b, s_, af in rows:
    p = pour_of(b)
    pours[p] += 1
    pour_authors[p][a] += 1
    m = HANDLE.search(b)
    pour_handles[p][m.group(1).lower() if m else '(no handle)'] += 1
    if p == '(bare)':
        bare_rows.append((d, a, b))

print()
print("=== pour totals (pour | rows | authors | handles) ===")
for p, c in pours.most_common():
    print(f"  {c:4d}  {len(pour_authors[p]):2d} authors  {p!r}  handles={dict(pour_handles[p])}")

print()
print("=== bare (no pour) rows ===")
print(f"count: {len(bare_rows)}")
for d, a, b in sorted(bare_rows):
    print(f"  {d} u/{a} | {b!r}")

print()
print("=== pour x author matrix (pours with >=2 authors) ===")
for p, c in pours.most_common():
    if len(pour_authors[p]) >= 2:
        print(f"  {p!r} ({c} rows): {dict(pour_authors[p].most_common())}")

print()
print("=== single-author pours ===")
for p, c in pours.most_common():
    if len(pour_authors[p]) == 1:
        print(f"  {p!r} ({c} rows): {dict(pour_authors[p])}")

print()
print("=== (1027) B17 Magic Hour second-attestation check ===")
b17mh = []
b19 = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    data = json.load(open(f))
    entries = data if isinstance(data, list) else data.get('entries', data.get('posts', []))
    for e in entries:
        b = e.get('brush') or ''
        if re.search(r'\bB17\b', b) and re.search(r'magic hour', b, re.I):
            b17mh.append((e.get('thread_date') or '', e.get('author') or '', b))
        if re.search(r'\bB19\b', b):
            b19.append((e.get('thread_date') or '', e.get('author') or '', b))
print(f"B17 Magic Hour rows: {len(b17mh)}")
for d, a, b in b17mh:
    print(f"  {d} u/{a} | {b!r}")
print(f"B19 brush rows: {len(b19)}")
for d, a, b in b19[:40]:
    print(f"  {d} u/{a} | {b!r}")
