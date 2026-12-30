#!/usr/bin/env python3
"""Census Wolf Whiskers 2016-gallery handle shapes in the SOTD corpus.
Backlog (778a): census gallery shapes with no dataset strings
(WW 1301, WWL7, DWW-NG, Scorpion, Tyrion, Illiad).
Backlog (778c): TSE's zero dataset strings — check non-brush fields /
brand-less strings.
Run 2026-12-15 ~03:06 CST."""
import json, re, collections, glob

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows += json.load(open(f))
print("rows:", len(rows), "max:", max(r.get('thread_date') or '' for r in rows))

FIELDS = ['razor','blade','brush','soap','preshave','aftershave','fragrance','bowl','other','notes']

def norm(s):
    return re.sub(r'[^a-z0-9]+', ' ', (s or '').lower()).strip()

# Gallery shapes from the 2016 Wayback captures (24 shapes):
# Bob, TSE, DWW-3, Julie, Bishop, Pi Day, Raptor, WWL7, WW-PJ, Odyssey,
# WW-Eagle, WW Roman Vase, PJ2, WW-Chubby I/II, Tuxedo, Illiad, LJ/Little
# Jonny, DWW-NG, WW Beehive, WW Tyrion, WW 1301, Scorpion
shapes = {
    'Bob': [r'\bbob\b'],
    'TSE': [r'\btse\b'],
    'DWW-3': [r'\bdww[- ]?3\b'],
    'Julie': [r'\bjulie\b'],
    'Bishop': [r'\bbishop\b'],
    'Pi Day': [r'\bpi day\b', r'\bpidays?\b'],
    'Raptor': [r'\braptor\b'],
    'WWL7': [r'\bwwl7\b', r'\bww[- ]?l7\b'],
    'WW-PJ': [r'\bww[- ]?pj\b'],
    'Odyssey': [r'\bodyssey\b'],
    'WW-Eagle': [r'\bww[- ]?eagle\b', r'\beagle\b'],
    'WW Roman Vase': [r'\broman vase\b'],
    'PJ2': [r'\bpj2\b', r'\bpj ?2\b'],
    'WW-Chubby': [r'\bchubby\b'],
    'Tuxedo': [r'\btuxedo\b'],
    'Illiad': [r'\billiad\b', r'\biliad\b'],
    'LJ / Little Jonny': [r'\blittle jonny\b', r'\blj\b'],
    'DWW-NG': [r'\bdww[- ]?ng\b'],
    'WW Beehive': [r'\bbeehive\b'],
    'WW Tyrion': [r'\btyrion\b'],
    'WW 1301': [r'\b1301\b', r'\bww[- ]?1301\b'],
    'Scorpion': [r'\bscorpion\b'],
}

def scan(pats, fields):
    hits = []
    for r in rows:
        for f in fields:
            v = r.get(f)
            if not v:
                continue
            if not isinstance(v, str):
                v = json.dumps(v)
            low = v.lower()
            if any(re.search(p, low) for p in pats):
                hits.append((r.get('thread_date'), r.get('author'), f, v))
                break
    return hits

for name, pats in shapes.items():
    brush_hits = scan(pats, ['brush'])
    all_hits = scan(pats, FIELDS)
    authors = sorted({h[1] for h in brush_hits})
    print(f"--- {name}: brush-field rows={len(brush_hits)} authors={authors} | all-field rows={len(all_hits)}")
    for h in brush_hits[:8]:
        print("    ", h[0], h[1], "|", h[3][:110])

# (778c) TSE deep check: any TSE string anywhere, and any brand-less
# 'TSE' token in non-brush fields; also check matched_2026.json
print("=== (778c) TSE all-field detail ===")
tse = scan([r'\btse\b'], FIELDS)
print("TSE all-field rows:", len(tse))
for h in tse[:20]:
    print("   ", h[0], h[1], h[2], "|", h[3][:130])

# Check matched files for TSE / 1301 / WWL7 as matched strings
import glob
for mf in sorted(glob.glob('/home/hatch/workspace/sotd/matched_20*.json')):
    try:
        m = json.load(open(mf))
    except Exception as e:
        print(mf, "load fail", e); continue
    s = json.dumps(m).lower()
    hits = {t: s.count(t) for t in ['tse', '1301', 'wwl7', 'dww-ng', 'scorpion', 'tyrion', 'illiad']}
    print(mf.split('/')[-1], hits)
