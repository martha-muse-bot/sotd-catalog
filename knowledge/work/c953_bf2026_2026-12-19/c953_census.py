"""Run 2026-12-19 ~22:06 EST — first-string watches.
(757)/(758) Stirling BF2026 nine scents; (776)/(777) Touque and Toucan
Meridian/Brûlé second-author + Taiga/Plume Noire/Limoeiro first-string;
(755) Rocnel 2023 Hybrid dataset watch.
Full corpus sotd_2016-2026 (242,884 rows expected; 2026 file max 2026-12-17).
Fields searched: soap, aftershave, fragrance, brush, razor, blade, preshave,
bowl, other, notes (notes flagged separately as narration, not strings).
"""
import json, glob, re
from collections import Counter, defaultdict

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print('total rows:', len(rows))
print('max thread_date:', max(r.get('thread_date','') for r in rows))

FIELDS = ['soap','aftershave','fragrance','brush','razor','blade','preshave','bowl','other']

def census(pat, label, field_filter=None):
    rx = re.compile(pat, re.I)
    hits = []
    for r in rows:
        for fld in FIELDS:
            v = r.get(fld) or ''
            if not isinstance(v, str): v = str(v)
            if rx.search(v):
                if field_filter and fld not in field_filter:
                    continue
                hits.append((r.get('thread_date',''), r.get('author',''), fld, v))
    print(f"\n== {label}: {len(hits)} field hits ==")
    by_author = Counter(a for _,a,_,_ in hits)
    print('authors:', dict(by_author))
    for d,a,f,v in sorted(hits)[:40]:
        print(f"  {d} {a} [{f}] {v!r}")
    if len(hits) > 40:
        print(f"  ... +{len(hits)-40} more (see json)")
    return hits

# BF2026 scents — Stirling-qualified where the name is generic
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

# Touque and Toucan — brand spellings Toque/Touque/Toucan
census(r'touque|toque and toucan|toucan', 'Touque and Toucan (all spellings)')
for scent in ['meridian','br.l.','taiga','plume noire','limoeiro','caprificus']:
    census(r'(touque|toque|toucan).{0,25}'+scent, f"T&T {scent}")

# Rocnel 2023 Hybrid
census(r'2023.{0,15}hybrid|hybrid.{0,15}2023', 'Rocnel 2023 Hybrid')
