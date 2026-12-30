#!/usr/bin/env python3
"""(812) SBS 2023+2024 Wayback-batch names vs dataset.
Batch names from Wayback collection snapshots:
  2023-08-12: Mitchell 26mm, Oxford 28mm, Shickley 26mm, Tobias 28mm ($50)
  2024-09-13: Belden 26mm, Bellevue 26mm, Elyria 28mm, Gresham 28mm,
              Nemaha 28mm, Ord 26mm, Royal 26mm, Solich 28mm, Union 26mm
              ($54/$60; all sold out by 2024-12-01)
Counts SBS brush-field rows per name across sotd_*_full.json.
"""
import json, glob, re, html, collections

NAMES = ['Mitchell','Oxford','Shickley','Tobias',
         'Belden','Bellevue','Elyria','Gresham','Nemaha','Ord','Royal','Solich','Union']
PAT = re.compile(r'summer\s*break|\bsbs\b', re.I)
rows_by = collections.defaultdict(list)
total_sbs = 0
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    d = json.load(open(f))
    for r in d:
        b = html.unescape(r.get('brush') or '')
        if not PAT.search(b):
            continue
        total_sbs += 1
        for n in NAMES:
            if re.search(r'\b' + re.escape(n) + r'\b', b, re.I):
                rows_by[n].append((r.get('thread_date',''), r.get('author',''), b))
print('total SBS brush rows:', total_sbs)
for n in NAMES:
    rs = rows_by.get(n, [])
    authors = sorted(set(a for _, a, _ in rs))
    dates = sorted(set(dt for dt, _, _ in rs))
    print(f"{n}: {len(rs)} rows / {len(authors)} authors" + (f" / {authors}" if authors else "") + (f" / {dates[0]}..{dates[-1]}" if dates else ""))
    for dt, a, b in rs[:4]:
        print(f"    {dt} {a}: {b[:150]}")
json.dump({n: rows_by.get(n, []) for n in NAMES},
          open('/home/hatch/workspace/sotd/knowledge/work/z_sbs_812_batch_census_2026-12-15.json','w'), indent=1)
