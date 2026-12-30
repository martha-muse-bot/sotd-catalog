#!/usr/bin/env python3
"""(1093) census: BrokenDinoDepot / 322 brush / ISS — brokenjaw622 + Priusaurus brushes.
Corpus: sotd_2016-2026_full.json (all years). Field-scoped, case-insensitive."""
import json, glob, re, collections

FIELDS = ['razor','blade','brush','soap','preshave','aftershave','fragrance','bowl','notes','other']
rows = []
for path in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(path) as f:
        rows.extend(json.load(f))
print(f"corpus rows: {len(rows)}")

def sval(v):
    if v is None:
        return ''
    if isinstance(v, str):
        return v
    return json.dumps(v, ensure_ascii=False)

def census(pat, fields=None, label=""):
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
    return hits

# 1. BrokenDinoDepot anywhere
h1 = census(r'brokendinodepot|broken\s*dino\s*depot', label="BrokenDinoDepot")
for r, f in h1:
    print(f"  {r['thread_date']} {r['author']} [{f}] brush={r.get('brush')!r} notes={(r.get('notes') or '')[:160]!r}")

# 2. "322" in brush field (word-boundary-ish)
h2 = census(r'\b322\b', fields=['brush'], label="322 in brush field")
for r, f in h2:
    print(f"  {r['thread_date']} {r['author']} brush={r.get('brush')!r}")

# 3. "ISS" in brush field (standalone token)
h3 = census(r'\bISS\b', fields=['brush'], label="ISS in brush field")
for r, f in h3:
    print(f"  {r['thread_date']} {r['author']} brush={r.get('brush')!r}")

# 4. "Ode To Bucket" — the Day-1 BrokenDinoDepot brush
h4 = census(r'ode to bucket', label="Ode To Bucket")
for r, f in h4:
    print(f"  {r['thread_date']} {r['author']} [{f}] brush={r.get('brush')!r}")

# 5. brokenjaw622 brush-field rows mentioning Priusaurus / Rad Dinosaur
h5 = census(r'priusaurus|rad dino', fields=['brush'], label="Priusaurus/Rad Dino in brush field")
for r, f in h5:
    print(f"  {r['thread_date']} {r['author']} brush={r.get('brush')!r}")

# 6. "322" anywhere by brokenjaw622 or Priusaurus (notes may gloss it)
for author in ('brokenjaw622', 'Priusaurus'):
    rx = re.compile(r'\b322\b')
    sub = [r for r in rows if r['author'] == author and any(rx.search(sval(r.get(f))) for f in FIELDS)]
    print(f"\n== '322' anywhere, author={author}: {len(sub)} rows ==")
    for r in sub:
        for f in FIELDS:
            v = r.get(f) or ''
            if rx.search(v):
                print(f"  {r['thread_date']} [{f}] {v[:200]!r}")

# 7. "ISS" anywhere by brokenjaw622 (notes may gloss it)
rx = re.compile(r'\bISS\b')
sub = [r for r in rows if r['author'] == 'brokenjaw622' and any(rx.search(sval(r.get(f))) for f in FIELDS)]
print(f"\n== 'ISS' anywhere, author=brokenjaw622: {len(sub)} rows ==")
for r in sub:
    for f in FIELDS:
        v = r.get(f) or ''
        if rx.search(v):
            print(f"  {r['thread_date']} [{f}] {v[:220]!r}")
