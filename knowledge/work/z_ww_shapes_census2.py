#!/usr/bin/env python3
"""WW-qualified brush-field census for Wolf Whiskers 2016-gallery shapes.
A brush string counts only if it names Wolf Whiskers (wolf/ww token)
AND the shape token. Follow-up to z_ww_shapes_census.py (generic names
Bob/Tuxedo/Chubby/Eagle/Bishop were polluted by other makers there).
Run 2026-12-15 ~03:06 CST."""
import json, re, glob, collections

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows += json.load(open(f))

shapes = {
    'Bob': [r'\bbob\b'],
    'TSE': [r'\btse\b'],
    'DWW-3': [r'\bdww[- ]?3\b'],
    'Julie': [r'\bjulie\b'],
    'Bishop': [r'\bbishop\b'],
    'Pi Day': [r'\bpi day\b'],
    'Raptor': [r'\braptor\b'],
    'WWL7': [r'\bwwl7\b', r'\bww[- ]?l7\b'],
    'WW-PJ': [r'\bww[- ]?pj\b'],
    'Odyssey': [r'\bodyssey\b'],
    'WW-Eagle': [r'\beagle\b'],
    'WW Roman Vase': [r'\broman vase\b'],
    'PJ2': [r'\bpj ?2\b'],
    'WW-Chubby': [r'\bchubby\b'],
    'Tuxedo': [r'\btuxedo\b'],
    'Illiad': [r'\billiad\b', r'\biliad\b'],
    'LJ / Little Jonny': [r'\blittle jonny\b', r'\blj\b'],
    'DWW-NG': [r'\bdww[- ]?ng\b'],
    'WW Beehive': [r'\bbeehive\b'],
    'WW Tyrion': [r'\btyrion\b'],
    'WW 1301': [r'\b1301\b'],
    'Scorpion': [r'\bscorpion\b'],
}

ww_pat = re.compile(r'\bwolf\b|\bww\b|wolf whiskers|wolfwhiskers', re.I)

for name, pats in shapes.items():
    hits = []
    for r in rows:
        v = r.get('brush')
        if not v or not isinstance(v, str):
            continue
        if not ww_pat.search(v):
            continue
        if any(re.search(p, v, re.I) for p in pats):
            hits.append((r.get('thread_date'), r.get('author'), v))
    authors = collections.Counter(h[1] for h in hits)
    yrs = sorted({h[0][:4] for h in hits}) if hits else []
    print(f"{name}: WW-qualified brush rows={len(hits)} authors={len(authors)} years={yrs}")
    print(f"    authors: {dict(authors)}")
    for h in hits[:3]:
        print("    ", h[0], h[1], "|", h[2][:100])
