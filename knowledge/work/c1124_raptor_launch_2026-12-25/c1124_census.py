#!/usr/bin/env python3
"""(1124) Raptor launch announcement hunt.
Corpus: sotd_2016-2026_full.json. Field-scoped, case-insensitive.
Questions: (a) earliest Raptor rows + who posted them; (b) any launch
gloss in Priusaurus's own posts Dec 2024-Jan 2025; (c) any notes-field
launch language ('new knot', 'launch', 'release', 'tester') near Raptor.
"""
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
            print(f"  {r['thread_date']} {r['author']} [{f}] brush={r.get('brush')!r} notes={sval(r.get('notes'))[:160]!r}")
    return hits

# 1. Raptor in brush field, earliest first
hits = census(r'raptor', fields=['brush'], label="Raptor in brush field")
print("\n--- earliest 15 Raptor brush rows ---")
for r, f in sorted(hits, key=lambda t: t[0]['thread_date'])[:15]:
    print(f"  {r['thread_date']} {r['author']} brush={r.get('brush')!r} notes={sval(r.get('notes'))[:200]!r}")

# 2. Raptor anywhere (catch notes-field launch language)
census(r'raptor', label="Raptor anywhere", verbose=False)

# 3. Priusaurus posts Dec 2024 - Feb 2025 (launch window), all fields
print("\n== Priusaurus posts 2024-12-01 .. 2025-02-28 ==")
win = [r for r in rows if r['author'] == 'Priusaurus' and '2024-12-01' <= r['thread_date'] <= '2025-02-28']
print(f"{len(win)} rows")
for r in sorted(win, key=lambda x: x['thread_date']):
    print(f"  {r['thread_date']} brush={r.get('brush')!r} notes={sval(r.get('notes'))[:220]!r}")

# 4. 'raptor' + launch-ish words in notes
census(r'raptor.{0,80}(new|launch|release|debut|introduc|tester|prototype)', fields=['notes'], label="Raptor + launch language in notes")
census(r'(new|launch|release|debut|introduc).{0,80}raptor', fields=['notes'], label="launch language + Raptor in notes")

# 5. RDC + Raptor in same row (any field)
rx_r = re.compile(r'raptor', re.I)
rx_d = re.compile(r'rad (dino|dinosaur)|rdc', re.I)
hits2 = [r for r in rows if rx_r.search(sval(r.get('brush'))) and (rx_d.search(sval(r.get('brush'))) or rx_d.search(sval(r.get('notes'))))]
print(f"\n== RDC + Raptor same row: {len(hits2)} ==")
for r in sorted(hits2, key=lambda x: x['thread_date'])[:20]:
    print(f"  {r['thread_date']} {r['author']} brush={r.get('brush')!r}")
