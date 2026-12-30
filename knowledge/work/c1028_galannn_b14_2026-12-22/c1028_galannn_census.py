import json, glob, re, collections
# All galannn brush-field rows mentioning DG / declaration / jefferson / b14 / magic hour
pats = {
 'galannn': re.compile(r'galannn', re.I),
}
rows = []
for f in sorted(glob.glob('sotd_*_full.json')):
    with open(f) as fh:
        data = json.load(fh)
    entries = data if isinstance(data, list) else data.get('entries', data.get('posts', []))
    for e in entries:
        author = e.get('author') or e.get('user') or ''
        if author.lower() != 'galannn':
            continue
        brush = e.get('brush') or ''
        if brush:
            rows.append((f, e.get('thread_date') or '', brush, e.get('notes') or ''))
print(f"galannn total brush rows: {len(rows)}")
dg = [r for r in rows if re.search(r'declaration|\bDG\b|jefferson|jeffo|b1[0-9]\b|magic hour|washington|chat', r[2], re.I)]
print(f"galannn DG-ish brush rows: {len(dg)}")
for f, d, b, n in dg:
    print(f"{d} | {b!r}")
print()
print("=== all galannn brush strings mentioning B14 (any case) ===")
for f, d, b, n in rows:
    if re.search(r'b14', b, re.I):
        print(f"{d} | {b!r}")
print()
print("=== galannn brush strings mentioning 'magic hour' ===")
for f, d, b, n in rows:
    if re.search(r'magic hour', b, re.I):
        print(f"{d} | {b!r}")
print()
print("=== galannn brush strings mentioning 'jefferson' ===")
for f, d, b, n in rows:
    if re.search(r'jefferson', b, re.I):
        print(f"{d} | {b!r}")
