#!/usr/bin/env python3
"""(1122) RDC house knots: Munchuridon fold-check + Manchuridon/Raptor re-verification.
Corpus: sotd_2016-2026_full.json. Field-scoped, case-insensitive."""
import json, glob, re, collections

FIELDS = ['razor', 'blade', 'brush', 'soap', 'preshave', 'aftershave', 'fragrance', 'bowl', 'notes', 'other']
rows = []
for path in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(path) as f:
        rows.extend(json.load(f))
print(f"corpus rows: {len(rows)}")
dates_all = sorted(r['thread_date'] for r in rows)
print("corpus date span:", dates_all[0], "->", dates_all[-1])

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
    ds = sorted(r['thread_date'] for r, _ in hits)
    if ds:
        print("date span:", ds[0], "->", ds[-1])
    if verbose:
        for r, f in hits:
            print(f"  {r['thread_date']} {r['author']} [{f}] brush={r.get('brush')!r}")
    return hits

# 1. The misspelling itself
census(r'munchuridon', label="Munchuridon (misspelling)")

# 2. Nebuloyalty anywhere
census(r'nebuloyalty', label="Nebuloyalty")

# 3. Manchuridon brush-field re-count (verify 117/9)
census(r'manchuridon', fields=['brush'], label="Manchuridon in brush field", verbose=False)

# 4. Manchuridon anywhere (any field) — catch notes-field mentions
census(r'manchuridon', label="Manchuridon anywhere", verbose=False)

# 5. Manchurion misspelling
census(r'manchurion', label="Manchurion (misspelling)")

# 6. Mancuridon typo
census(r'mancuridon', label="Mancuridon (typo)")

# 7. Raptor in brush field, RDC context
h = census(r'raptor', fields=['brush'], label="Raptor in brush field", verbose=False)
rdc = [x for x in h if re.search(r'rad dino|rad dinosaur|priusaurus', sval(x[0].get('brush')), re.I)]
print(f"  of which RDC-context: {len(rdc)} rows; authors: {dict(collections.Counter(r['author'] for r, _ in rdc))}")
nonrdc = [x for x in h if x not in rdc]
print(f"  non-RDC Raptor brush rows: {len(nonrdc)}")
for r, f in nonrdc:
    print(f"    {r['thread_date']} {r['author']} brush={r.get('brush')!r}")
# Raptor + Synthetic/Synth in brush field
census(r'raptor.*synth|synth.*raptor', fields=['brush'], label="Raptor + synth in brush field", verbose=False)

# 8. DinoBoar + High Mountain Rex quick re-counts (four-knot table)
census(r'dinoboar', fields=['brush'], label="DinoBoar in brush field", verbose=False)
census(r'high mountain rex|hmr.*rex|rex silvertip', fields=['brush'], label="High Mountain Rex in brush field", verbose=False)
census(r'brontoboar|black boarty', fields=['brush'], label="BrontoBoar / Black Boarty", verbose=False)

# 9. "Nebuloyalty" handle name without knot — any other knot in Nebuloyalty strings?
rx = re.compile(r'nebuloyalty', re.I)
for r in rows:
    b = sval(r.get('brush'))
    if rx.search(b) and not re.search(r'munchuridon|manchuridon', b, re.I):
        print(f"  NEBULOYALTY non-Manchuridon brush row: {r['thread_date']} {r['author']} brush={b!r}")
