import json, glob, re
from collections import Counter, defaultdict

files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
rows = []
for f in files:
    with open(f) as fh:
        rows.extend(json.load(fh))
print("corpus rows:", len(rows))

def census(pat, fields=None):
    hits = []
    rx = re.compile(pat, re.I)
    for r in rows:
        for k, v in r.items():
            if fields and k not in fields:
                continue
            if isinstance(v, str) and rx.search(v):
                hits.append((r, k))
                break
    return hits

# 11712 anywhere and in brush field
for pat, label in [(r'11712', '11712 any-field'),
                   (r'\b11137\b', '11137 any-field')]:
    h = census(pat)
    print(f"\n{label}: {len(h)} rows")
    by_author = Counter(x[0].get('author','?') for x in h)
    by_field = Counter(x[1] for x in h)
    print("  by author:", dict(by_author))
    print("  by field:", dict(by_field))
    strs = Counter((x[0].get('brush') or x[0].get('razor') or '') for x in h)
    for s, c in strs.most_common(15):
        print(f"   {c}x {s!r}")

# brush-field substring census for both codes, distinct strings
for code in ['11712', '11137']:
    h = census(code, fields={'brush'})
    strs = Counter(x[0].get('brush','') for x in h)
    yrs = Counter(str(x[0].get('date',''))[:4] for x in h)
    print(f"\nbrush-field '{code}': {len(h)} rows / {len(set(x[0].get('author') for x in h))} authors; years {dict(sorted(yrs.items()))}")
    for s, c in strs.most_common(20):
        print(f"   {c}x {s!r}")
