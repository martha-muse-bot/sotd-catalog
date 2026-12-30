#!/usr/bin/env python3
"""(1216) ST-2 genuine-token census, run 2026-12-29 ~05:06 CST.
Word-boundary token match — bare-substring 'ST-2' bleeds on 'CST-24'
(guitar model) and imgur hashes ('Hst2unR'). Run from ~/workspace/sotd.
"""
import json, glob, re
from collections import Counter
files = sorted(glob.glob('sotd_2016_full.json')) + sorted(glob.glob('sotd_201[7-9]_full.json')) + sorted(glob.glob('sotd_202*_full.json'))
pat = re.compile(r'(?<![A-Za-z])ST-?2(?![0-9A-Za-z])')
authors = Counter(); rows = 0
for f in files:
    d = json.load(open(f))
    items = d if isinstance(d, list) else d.get('entries', d)
    for r in items:
        if any(isinstance(v, str) and pat.search(v) for v in r.values()):
            rows += 1
            authors[r.get('author')] += 1
print('GENUINE ST-2 token rows:', rows)
print('distinct authors:', len(authors))
print(authors.most_common(16))
