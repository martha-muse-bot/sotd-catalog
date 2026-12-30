#!/usr/bin/env python3
"""(1207) Run 2026-12-28 ~07:06 CST.
Targets:
 (1201) 'Stirling menthol balm' shorthand rows — read all.
 (1202) 'STD' rows ('stirling std aftershave + balm') — read all.
 (755) Rocnel 2023 Hybrid dataset watch.
 (757)/(758) Stirling BF2026 first strings: Liguria, Peffercorn, Rejuvenation (Goron recheck).
 (776) Touque Meridian / Brule second-author watch.
 (777) Touque Taiga / Plume Noire / Limoeiro first-string watch.
 (1206) BFCM-9 first attestations (all 9 scents, any field).
 (1203) Duchess balm rows (any field).
"""
import json, glob, re, collections

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    rows.extend(json.load(open(f)))
print('rows', len(rows), 'max thread_date', max(r.get('thread_date','') for r in rows))

FIELDS = ['razor','blade','brush','soap','preshave','aftershave','fragrance','other','notes']

def show(tag, hits, fields=None):
    print(f"\n=== {tag}: {len(hits)} rows ===")
    for r in hits:
        d = r.get('thread_date'); a = r.get('author')
        segs = []
        for k in FIELDS:
            v = r.get(k)
            if v:
                segs.append(f"{k}={v!r}")
        print(f"  {d} {a}: " + " | ".join(segs))

def search(pat, fields=None):
    rx = re.compile(pat, re.I)
    out = []
    for r in rows:
        for k in (fields or FIELDS):
            v = r.get(k)
            if v and rx.search(str(v)):
                out.append(r); break
    return out

# (1201) menthol balm
show('(1201) stirling menthol balm', search(r'stirling[^|]{0,40}menthol[^|]{0,20}balm|menthol[^|]{0,20}balm[^|]{0,40}stirling', ['aftershave','notes','other']))
# also bare 'menthol balm' with stirling anywhere in row
show('(1201b) menthol balm anywhere + stirling in row', [r for r in rows if any(re.search(r'menthol.{0,15}balm', str(r.get(k) or ''), re.I) for k in FIELDS) and any('stirling' in str(r.get(k) or '').lower() for k in FIELDS)])

# (1202) STD
show('(1202) stirling std', search(r'stirling.{0,10}\bstd\b', ['aftershave','notes','other','soap','fragrance']))

# (755) Rocnel 2023 hybrid
show('(755) 2023 hybrid', search(r'2023.{0,15}hybrid|hybrid.{0,15}2023', ['razor','notes','other']))
show('(755b) rocnel hybrid', search(r'rocnel.{0,20}hybrid|hybrid.{0,20}rocnel', ['razor','notes','other']))

# (757)/(758) BF2026 remaining scents
for s in ['Liguria','Peffercorn','Rejuvenation','Goron Spice']:
    show(f'BF2026 {s}', search(r'stirling.{0,30}'+re.escape(s)+r'|'+re.escape(s)+r'.{0,30}stirling'))

# (776)/(777) Touque
for s in ['Meridian','Brul','Brule','Taiga','Plume Noire','Limoeiro','Touque','Toque','Toucan']:
    show(f'Touque {s}', search(re.escape(s)))

# (1206) BFCM-9 all nine, any field, stirling context
for s in ['Brutish','Goron Spice','Liguria','Mellon','Peffercorn','Rejuvenation','Senescence','Verbena','Yue']:
    hits = search(r'stirling.{0,30}'+re.escape(s))
    print(f"(1206) BFCM {s}: {len(hits)} stirling-context rows; dates {sorted(set(r.get('thread_date','') for r in hits))[:3]}..{sorted(set(r.get('thread_date','') for r in hits))[-3:]} authors {sorted(set(r.get('author','') for r in hits))}")

# (1203) Duchess balm
show('(1203) Duchess balm', search(r'duchess.{0,20}balm|balm.{0,20}duchess'))
show('(1203b) Duchess any', search(r'duchess'))
