#!/usr/bin/env python3
"""(1069)/(1071) follow-ups."""
import json, re, glob
from collections import Counter
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
WW = re.compile(r'wild[\s\-]?west|wwbw', re.I)
wwb = [r for r in rows if r.get('brush') and WW.search(r['brush'])]

print("== FredBikes9876 distinct brush strings (all years) ==")
fred = [r for r in rows if r['author'] == 'FredBikes9876']
print(f"  {len(fred)} total rows")
for s, c in Counter(r.get('brush') or '' for r in fred).most_common(30):
    print(f"    {c}x {s!r}")
print("  Fred rows with SHD anywhere (brush/notes/other):",
      sum(1 for r in fred if re.search(r'\bshd\b', ' '.join(str(r.get(f) or '') for f in ('brush','notes','other')), re.I)))
print("  Fred rows with Maggard anywhere:",
      sum(1 for r in fred if re.search(r'maggard', ' '.join(str(r.get(f) or '') for f in ('brush','notes','other','soap','razor')), re.I)))

print("\n== WWBW rows naming a third-party knot maker in the brush string ==")
TP = {
 'maggard': re.compile(r'maggard', re.I),
 'ap shave co': re.compile(r'ap[\s\-]?shave|apshaveco|synbad|2bed|2-bed', re.I),
 'turn n shave': re.compile(r'turn[\s\-]?n[\s\-]?shave|turnnshave|\btns\b', re.I),
 'oumo': re.compile(r'oumo|fanchurian', re.I),
 'declaration/dg knot': re.compile(r'declaration|dg b\d|/b\d{1,2}\b', re.I),
 'elite': re.compile(r'\belite\b', re.I),
 'black mag': re.compile(r'black mag', re.I),
 'wolf whiskers': re.compile(r'wolf whiskers', re.I),
 'simpson': re.compile(r'simpson', re.I),
}
for k, pat in TP.items():
    rs = [r for r in wwb if pat.search(r['brush'] or '')]
    print(f"  {k}: {len(rs)} rows, {len(set(r['author'] for r in rs))} authors")
    for s, c in Counter(r['brush'] for r in rs).most_common(4):
        print(f"      {c}x {s!r}")

print("\n== WWBW rows: bare knot-type tokens WITHOUT a third-party maker named ==")
def has_tp(b):
    return any(p.search(b) for p in TP.values())
for tok, pat in [('tuxedo', re.compile(r'tuxedo', re.I)),
                 ('cashmere', re.compile(r'cashmere', re.I)),
                 ('boss', re.compile(r'\bboss\b', re.I)),
                 ('timberwolf', re.compile(r'timberwolf', re.I)),
                 ('2-band', re.compile(r'2[\s\-]?band|two[\s\-]?band', re.I)),
                 ('silvertip', re.compile(r'silvertip', re.I))]:
    rs = [r for r in wwb if pat.search(r['brush'] or '')]
    bare = [r for r in rs if not has_tp(r['brush'] or '')]
    print(f"  {tok}: {len(rs)} total, {len(bare)} bare (no third-party maker named)")
    for s, c in Counter(r['brush'] for r in bare).most_common(5):
        print(f"      {c}x {s!r}")

print("\n== corpus-wide bullseye / adobe / panda brush rows (any maker) ==")
for tok, pat in [('bullseye', re.compile(r'bullseye|bull[\s\-]?eye', re.I)),
                 ('adobe', re.compile(r'\badobe\b', re.I)),
                 ('panda', re.compile(r'\bpanda\b', re.I))]:
    rs = [r for r in rows if r.get('brush') and pat.search(r['brush'])]
    print(f"  {tok}: {len(rs)} rows")
    for s, c in Counter(r['brush'] for r in rs).most_common(10):
        print(f"      {c}x {s!r}")

print("\n== WWBW rows where the knot is named ONLY in notes (brush has no knot token) ==")
KNOT = re.compile(r'sweet[\s\-]?spot|silvertip|2[\s\-]?band|timberwolf|tuxedo|cashmere|plissoft|boss|adobe|panda|bullseye|\bshd\b|badger|boar|synth', re.I)
n = 0
for r in wwb:
    if not KNOT.search(r.get('brush') or '') and KNOT.search(r.get('notes') or ''):
        n += 1
        if n <= 12:
            print(f"  {r['thread_date']} {r['author']} brush={r['brush']!r}")
            for line in (r.get('notes') or '').split('\n'):
                if KNOT.search(line):
                    print(f"      NOTE: {line.strip()[:220]}")
print(f"  total: {n}")
