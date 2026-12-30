#!/usr/bin/env python3
"""(1122) follow-up: BrontoBoar vs Black Boarty split; RDC Raptor first-use dates;
jbird996 'other'-field Manchuridon rows; non-synth Raptor rows."""
import json, glob, re, collections

FIELDS = ['razor', 'blade', 'brush', 'soap', 'preshave', 'aftershave', 'fragrance', 'bowl', 'notes', 'other']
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

def census(pat, fields=None, label="", verbose=False):
    rx = re.compile(pat, re.I)
    hits = []
    for r in rows:
        for fld in (fields or FIELDS):
            v = sval(r.get(fld))
            if rx.search(v):
                hits.append((r, fld))
                break
    print(f"\n== {label} [{pat}]: {len(hits)} rows ==")
    print("authors:", dict(collections.Counter(r['author'] for r, _ in hits)))
    ds = sorted(r['thread_date'] for r, _ in hits)
    if ds:
        print("date span:", ds[0], "->", ds[-1])
    if verbose:
        for r, f in hits:
            print(f"  {r['thread_date']} {r['author']} [{f}] brush={r.get('brush')!r} other={r.get('other')!r} notes={(r.get('notes') or '')[:120]!r}")
    return hits

census(r'brontoboar', fields=['brush'], label="BrontoBoar", verbose=True)
census(r'black boarty', fields=['brush'], label="Black Boarty", verbose=True)
census(r'manchuridon', fields=['other'], label="Manchuridon in 'other' field (jbird996?)", verbose=True)
census(r'manchuridon', fields=['notes'], label="Manchuridon in notes field", verbose=True)

# RDC Raptor: earliest RDC-context row (handle the RDC/RadDino abbreviations)
rx = re.compile(r'raptor', re.I)
rdc_rx = re.compile(r'rad\s*dino|rad dinosaur|priusaurus|\brdc\b', re.I)
hits = [(r, f) for r in rows for f in ['brush'] if rx.search(sval(r.get(f))) and rdc_rx.search(sval(r.get('brush')))]
print(f"\n== RDC-context Raptor (broad regex incl. RDC/RadDino): {len(hits)} rows ==")
print("authors:", dict(collections.Counter(r['author'] for r, _ in hits)))
ds = sorted((r['thread_date'], r['author'], r.get('brush')) for r, _ in hits)
for d, a, b in ds[:8]:
    print(f"  earliest: {d} {a} brush={b!r}")
print("  latest:", ds[-1][0], ds[-1][1], repr(ds[-1][2]))

# Raptor rows WITHOUT synth/synthetic in the string (what do they say?)
hits2 = [(r) for r in rows if rx.search(sval(r.get('brush'))) and not re.search(r'synth', sval(r.get('brush')), re.I)]
print(f"\n== Raptor brush rows WITHOUT 'synth': {len(hits2)} ==")
print("authors:", dict(collections.Counter(r['author'] for r in hits2)))
for r in sorted(hits2, key=lambda r: r['thread_date'])[:15]:
    print(f"  {r['thread_date']} {r['author']} brush={r.get('brush')!r}")
