import json, glob, re, collections
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
tot_rows = 0
brush_rows = []
for f in files:
    data = json.load(open(f))
    tot_rows += len(data)
    for r in data:
        b = (r.get('brush') or '')
        if b:
            brush_rows.append((f[-13:-9], r))
print("total rows", tot_rows, "brush-field rows", len(brush_rows))
def show(pat, label, field='brush'):
    hits = []
    for y, r in brush_rows:
        v = (r.get(field) or '')
        if re.search(pat, v, re.I):
            hits.append((y, r.get('author','?'), v, r.get('date','?')))
    print(f"\n### {label}: {len(hits)} brush-field rows")
    authors = collections.Counter(a for _,a,_,_ in hits)
    print("authors:", dict(authors))
    years = collections.Counter(y for y,_,_,_ in hits)
    print("years:", dict(sorted(years.items())))
    distinct = collections.Counter(v for _,_,v,_ in hits)
    for s,c in distinct.most_common(60):
        print(f"  {c:4d}  {s}")
    return hits
# 1. black fiber strings
show(r'black\s*fiber', 'black fiber (brush field)')
# 2. black mag strings (full census re-verify)
show(r'black\s*mag', 'black mag (brush field)')
# 3. maggard + black (any black maggard knot phrasing)
show(r'maggard[^|]{0,40}black|black[^|]{0,40}maggard', 'maggard+black proximity (brush field)')
# 4. brown synthetic / faux horse in brush field (context for 589334 mapping)
show(r'brown\s*synthetic|faux\s*horse', 'brown synthetic / faux horse (brush field)')
