"""Run 2026-12-24 ~18:06 EST — watch-census sweep of the oldest open items
against the Dec 18-20 data (2026 file 18,991 rows, max 2026-12-20).
Items: (757)/(758) Stirling BF2026 nine scents first strings;
(755) Rocnel 2023 Hybrid; (776)/(777) Touque and Toucan;
(795) RDC Blue Skys / Enigma; (785) RazoRock EZ1;
(799) SBS "GP" expansion — any new gloss in notes.
Full corpus sotd_2016-2026 (242,991 rows expected).
Fields: soap, aftershave, fragrance, brush, razor, blade, preshave, bowl, other.
Notes searched separately (narration, not strings).
"""
import json, glob, re
from collections import Counter

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print('total rows:', len(rows))
print('max thread_date:', max(r.get('thread_date','') for r in rows))
d26 = json.load(open('/home/hatch/workspace/sotd/sotd_2026_full.json'))
print('2026 rows:', len(d26), 'max:', max(r.get('thread_date','') for r in d26))
print('new rows >=2026-12-18:', sum(1 for r in rows if r.get('thread_date','') >= '2026-12-18'))
print('new rows >=2026-12-18 (2026 file):', sum(1 for r in d26 if r.get('thread_date','') >= '2026-12-18'))

FIELDS = ['soap','aftershave','fragrance','brush','razor','blade','preshave','bowl','other']

def census(pat, label, cap=60):
    rx = re.compile(pat, re.I)
    hits = []
    for r in rows:
        for fld in FIELDS:
            v = r.get(fld) or ''
            if not isinstance(v, str): v = str(v)
            if rx.search(v):
                hits.append((r.get('thread_date',''), r.get('author',''), fld, v))
    print(f"\n== {label}: {len(hits)} field hits ==")
    print('authors:', dict(Counter(a for _,a,_,_ in hits)))
    new = [h for h in hits if h[0] >= '2026-12-18']
    print(f'new >=2026-12-18: {len(new)}')
    for d,a,f,v in sorted(hits)[:cap]:
        mark = ' NEW' if d >= '2026-12-18' else ''
        print(f"  {d} {a} [{f}] {v!r}{mark}")
    if len(hits) > cap:
        print(f"  ... +{len(hits)-cap} more")
    return hits

# BF2026 nine scents — Stirling-qualified where the name is generic
for scent, pat in [
    ('Liguria', r'stirling.{0,20}liguria|liguria.{0,20}stirling'),
    ('Goron Spice', r'goron'),
    ('Verbena', r'stirling.{0,20}verbena|verbena.{0,20}stirling'),
    ('Peffercorn', r'peffercorn'),
    ('Mellon', r'stirling.{0,20}mellon|mellon.{0,20}stirling'),
    ('Yue', r'stirling.{0,20}yue|yue.{0,20}stirling'),
    ('Brutish', r'brutish'),
    ('Rejuvenation', r'rejuvenation'),
    ('Senescence', r'senescence'),
]:
    census(pat, f"BF2026 {scent}")

# bare Liguria / Peffercorn (unqualified) to catch unbranded first strings
census(r'liguria', 'bare Liguria (all fields)')
census(r'peffercorn', 'bare Peffercorn (all fields)')

# Touque and Toucan
census(r'touque|toque and toucan|toucan', 'Touque and Toucan (all spellings)')
for scent in ['meridian','br.l.','taiga','plume noire','limoeiro','caprificus']:
    census(r'(touque|toque|toucan).{0,25}'+scent, f"T&T {scent}")

# Rocnel 2023 Hybrid
census(r'2023.{0,15}hybrid|hybrid.{0,15}2023', 'Rocnel 2023 Hybrid')
census(r'rocnel.{0,20}hybrid|hybrid.{0,20}rocnel', 'Rocnel Hybrid (any)')

# RDC Blue Skys / Enigma
census(r'blue skys', 'RDC Blue Skys')
census(r'enigma', 'Enigma (all fields)')

# RazoRock EZ1
census(r'ez1', 'RazoRock EZ1')
census(r'ez1.{0,15}plus|plus.{0,15}ez1', 'EZ1 PLUS+')

# SBS GP — field rows + notes gloss check
census(r'\bgp\b', 'SBS GP (word-boundary)')
print("\n== notes-field 'gp' gloss check ==")
n = 0
for r in rows:
    nt = (r.get('notes') or '')
    if re.search(r'\bgp\b', nt, re.I):
        n += 1
        if n <= 15:
            print(f"  {r.get('thread_date','')} {r.get('author','')} | {nt[:220]!r}")
print('notes GP rows:', n)

# notes-field narration for the two zero-row scents
for term in ('liguria','peffercorn'):
    print(f"\n== notes {term} ==")
    n = 0
    for r in rows:
        nt = (r.get('notes') or '')
        if term in nt.lower():
            n += 1
            if n <= 10:
                print(f"  {r.get('thread_date','')} {r.get('author','')} | {nt[:200]!r}")
    print(f'notes {term}: {n}')
