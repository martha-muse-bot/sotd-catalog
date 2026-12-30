import json, glob
from collections import Counter

# Full-corpus Manchuridon-family census: every row whose JSON mentions
# Manchuridon / Munchuridon / Manchurion, grouped by author + brush string.
# Goal: find every cross-maker use (brush handle NOT RDC).
c = Counter()
cross = []
total = 0
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    d = json.load(open(f))
    for r in d:
        s = json.dumps(r)
        if 'Manchuridon' in s or 'Munchuridon' in s or 'Manchurion' in s:
            total += 1
            b = (r.get('brush') or '')
            c[(r.get('author'), b[:60])] += 1
            if b and 'Rad Dinosaur' not in b and 'RDC' not in b and 'Rad Dino' not in b:
                cross.append((f.split('/')[-1], r.get('thread_date'), r.get('author'), b))
print('total Manchuridon-family rows (all files):', total)
print('distinct author/brush combos:', len(c))
for k, v in sorted(c.items(), key=lambda x: -x[1]):
    print(v, k)
print('CROSS-MAKER rows (brush string names no RDC/Rad Dino):')
for x in cross:
    print(' ', x)

# Raptor cross-maker check (loose-knot channel, second knot)
print()
print('Raptor in non-RDC handles:')
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    d = json.load(open(f))
    for r in d:
        b = (r.get('brush') or '')
        if 'Raptor' in b and 'Rad Dinosaur' not in b and 'RDC' not in b and 'Rad Dino' not in b:
            print(' ', f.split('/')[-1], r.get('thread_date'), r.get('author'), '|', b[:100])
