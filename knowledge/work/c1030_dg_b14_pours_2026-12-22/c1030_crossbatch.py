#!/usr/bin/env python3
"""(1030) cross-batch check: Envy / Merman / WWBW / Nematta / Ivory across all
DG batches, to tell B14-only pours from re-pours and handle colorways."""
import json, glob, re, collections

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    data = json.load(open(f))
    entries = data if isinstance(data, list) else data.get('entries', data.get('posts', []))
    for e in entries:
        b = e.get('brush') or ''
        if re.search(r'declaration|\bDG\b', b, re.I):
            rows.append((e.get('thread_date') or '', e.get('author') or '', b))

for name, pat in [
    ('Envy', re.compile(r'envy', re.I)),
    ('Merman', re.compile(r'merman', re.I)),
    ('WWBW', re.compile(r'wwbw', re.I)),
    ('Nematta/Nemata', re.compile(r'nematta|nemata', re.I)),
    ('Ivory (Dogwood)', re.compile(r'dogwood.*ivory|ivory.*dogwood', re.I)),
    ('BoK2.0', re.compile(r'bok2', re.I)),
    ('4Dogwood', re.compile(r'4dogwood', re.I)),
]:
    sel = [(d, a, b) for d, a, b in rows if pat.search(b)]
    print(f"=== {name}: {len(sel)} rows ===")
    c = collections.Counter()
    for d, a, b in sel:
        m = re.search(r'\bB(\d+)\b', b)
        c[(m.group(0) if m else '(no batch)', a)] += 1
    for k, n in sorted(c.items()):
        print(f"  {n:4d}  {k}")
    for d, a, b in sel[:6]:
        print(f"    e.g. {d} u/{a} | {b[:120]!r}")
    print()
