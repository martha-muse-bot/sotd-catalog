#!/usr/bin/env python3
"""(1125) 'I.S.T.' expansion — Priusaurus's Aug 2026 'I.S.T. Special' test handle (BrontoBoar).
Corpus: sotd_2016-2026_full.json. Field-scoped, case-insensitive.
Also cross-checks (1121) 'ISS' (brokenjaw622's 'ISS Special') in the same pass."""
import json, glob, re, collections

FIELDS = ['razor', 'blade', 'brush', 'soap', 'preshave', 'aftershave', 'fragrance', 'bowl', 'notes', 'other']
rows = []
for path in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(path) as f:
        rows.extend(json.load(f))
print(f"corpus rows: {len(rows)}")
ds = sorted(r['thread_date'] for r in rows)
print("corpus date span:", ds[0], "->", ds[-1])

def sval(v):
    if v is None:
        return ''
    if isinstance(v, str):
        return v
    return json.dumps(v, ensure_ascii=False)

def census(pat, fields=None, label="", verbose=True):
    rx = re.compile(pat, re.I)
    hits = []
    for r in rows:
        for fld in (fields or FIELDS):
            v = sval(r.get(fld))
            if rx.search(v):
                hits.append((r, fld))
                break
    print(f"\n== {label} [{pat}] fields={fields or 'ALL'}: {len(hits)} rows ==")
    by_author = collections.Counter(r['author'] for r, _ in hits)
    print("authors:", dict(by_author))
    by_field = collections.Counter(f for _, f in hits)
    print("first-hit fields:", dict(by_field))
    dates = sorted(r['thread_date'] for r, _ in hits)
    if dates:
        print("date span:", dates[0], "->", dates[-1])
    if verbose:
        for r, f in hits:
            print(f"  {r['thread_date']} {r['author']} [{f}] brush={r.get('brush')!r} notes={sval(r.get('notes'))[:200]!r}")
    return hits

# 1. I.S.T. in any form
census(r'i\.?\s*s\.?\s*t\.?\s*special', label="I.S.T. Special (any punctuation)")
census(r'\bi\.?s\.?t\.?\b', label="bare I.S.T. token")
# 2. BrontoBoar context
census(r'brontoboar', label="BrontoBoar")
# 3. ISS Special (1121 cross-check)
census(r'\biss\b.{0,20}special|\bspecial\b.{0,20}\biss\b', label="ISS Special")
census(r'\biss\b', label="bare ISS token", verbose=False)
# 4. Priusaurus's other test-knot/handle names for pattern: 'Tester', 'Special'
census(r'priusaurus', fields=['notes'], label="Priusaurus in notes", verbose=False)
