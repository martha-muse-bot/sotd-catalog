import json, glob, re, collections
rows = []
for f in sorted(glob.glob('sotd_*_full.json')):
    with open(f) as fh:
        data = json.load(fh)
    entries = data if isinstance(data, list) else data.get('entries', data.get('posts', []))
    for e in entries:
        b = e.get('brush') or ''
        if re.search(r'\bB14\b', b) and re.search(r'declaration|\bDG\b|jeff', b, re.I):
            rows.append((e.get('thread_date') or '', e.get('author') or '', b))
print(f"DG B14 brush rows: {len(rows)}")
by_author = collections.Counter(a for _, a, _ in rows)
print("authors:", len(by_author), dict(by_author))
print()
print("=== rows naming Magic Hour ===")
for d, a, b in rows:
    if re.search(r'magic hour', b, re.I):
        print(f"{d} u/{a} | {b!r}")
print()
print("=== distinct DG B14 Jefferson strings (pour census) ===")
jeff = [ (d,a,b) for d,a,b in rows if re.search(r'jeff', b, re.I) ]
print(f"Jefferson/Jeffington/Jeffo B14 rows: {len(jeff)}")
pours = collections.Counter()
for d, a, b in jeff:
    # crude pour extraction: strip known tokens
    s = re.sub(r'(?i)declaration grooming|declaration|\bDG\b|28mm|26mm|24mm|\bB14\b|jefferson|jeffington|jeffo|washo|washington|["“”]|&quot;|\(.*?\)|\[.*?\]', ' ', b)
    s = re.sub(r'\s+', ' ', s).strip(' -|')
    pours[s or '(bare)'] += 1
for p, c in pours.most_common():
    print(f"  {c:4d}  {p!r}")
print()
print("=== bare 'B14 Jefferson' rows by author ===")
bare = [ (d,a,b) for d,a,b in rows if re.search(r'(?i)^(declaration|DG)\s+(B14\s+Jefferson|Jefferson\s+B14)\s*$', b.strip()) ]
print(f"bare rows: {len(bare)}")
print(collections.Counter(a for _, a, _ in bare))
for d, a, b in bare:
    print(f"  {d} u/{a} | {b!r}")
