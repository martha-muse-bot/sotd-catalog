import json, glob, re, collections
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
rows = []
for f in files:
    data = json.load(open(f))
    for r in data:
        rows.append((f[-13:-9], r))
print("total rows", len(rows))
# A. the 5 Maggard black-fiber rows: author/date/full row
print("\n### A. Maggard 'black fiber' rows (all fields shown)")
for y, r in rows:
    b = (r.get('brush') or '')
    if re.search(r'maggard', b, re.I) and re.search(r'black\s*fiber', b, re.I):
        print(f"  {y} {r.get('date')} {r.get('author')} :: {b!r}")
# B. bare 22mm black synthetic Maggard strings (no 'fiber', no 'mag', no 'black & white', no 'B&W')
print("\n### B. Maggard 22mm black synthetic, bare (no fiber/mag/B&W) — brush field")
pat = re.compile(r'maggard', re.I)
hits = []
for y, r in rows:
    b = (r.get('brush') or '')
    if pat.search(b) and re.search(r'22\s*mm', b) and re.search(r'black', b, re.I) \
       and not re.search(r'black\s*fiber|black\s*mag|black\s*&?\s*white|b&w|black\s*resin|shd|tuxedo', b, re.I):
        hits.append((y, r.get('author','?'), r.get('date','?'), b))
print("rows:", len(hits), "authors:", dict(collections.Counter(a for _,a,_,_ in hits)))
print("years:", dict(sorted(collections.Counter(y for y,_,_,_ in hits).items())))
for s,c in collections.Counter(v for _,_,_,v in hits).most_common(40):
    print(f"  {c:4d}  {s}")
# C. notes-field 'black mag' / greatblackowl
print("\n### C. notes-field 'black mag' rows")
n = 0
for y, r in rows:
    nt = (r.get('notes') or '')
    if re.search(r'black\s*mag', nt, re.I):
        n += 1
        print(f"  {y} {r.get('date')} {r.get('author')} :: brush={r.get('brush')!r} :: notes={nt[:220]!r}")
print("notes black-mag rows:", n)
# D. 'Maggard Razors 22mm Black' exact string authors
print("\n### D. 'Maggard Razors 22mm Black' rows")
hits = [(y, r.get('author'), r.get('date')) for y, r in rows if (r.get('brush') or '') == 'Maggard Razors 22mm Black']
print("rows:", len(hits), "authors:", dict(collections.Counter(a for _,a,_ in hits)), "years:", dict(sorted(collections.Counter(y for y,_,_ in hits).items())))
for h in hits[:12]: print("  ", h)
# E. any 'black fiber' in notes field (Maggard context)
print("\n### E. notes-field 'black fiber' + maggard")
n = 0
for y, r in rows:
    nt = (r.get('notes') or '')
    if re.search(r'black\s*fiber', nt, re.I) and re.search(r'maggard', (r.get('brush') or '') + ' ' + nt, re.I):
        n += 1
        print(f"  {y} {r.get('date')} {r.get('author')} :: brush={r.get('brush')!r} :: notes={nt[:200]!r}")
print("rows:", n)
