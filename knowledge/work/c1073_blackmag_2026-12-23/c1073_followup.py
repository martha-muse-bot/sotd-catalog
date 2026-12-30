import json, glob, re
from collections import Counter, defaultdict

files = sorted(glob.glob('sotd_20*_full.json'))
rows = []
for f in files:
    with open(f) as fh:
        rows.extend(json.load(fh))
pat = re.compile(r'black\s*mag', re.I)
hits = [r for r in rows if isinstance(r.get('brush'), str) and pat.search(r['brush'])]

# per-string author + date range
bystr = defaultdict(list)
for r in hits:
    bystr[r['brush']].append(r)
for s, rs in sorted(bystr.items(), key=lambda kv: -len(kv[1])):
    auths = Counter(x['author'] for x in rs)
    dates = sorted(x['thread_date'] for x in rs)
    print(f"{len(rs)}x  {s!r}")
    print(f"    authors: {dict(auths)}  dates: {dates[0]} .. {dates[-1]}")

print()
print("=== EavestheGiant black-mag rows: notes mentioning the knot ===")
for r in hits:
    if r['author'] == 'EavestheGiant' and r.get('notes'):
        n = r['notes']
        if re.search(r'mag|knot|synth', n, re.I):
            print(f"  {r['thread_date']}: {n[:300]!r}")

print()
print("=== all notes-field black-mag rows (any author) ===")
for r in rows:
    if isinstance(r.get('notes'), str) and pat.search(r['notes']):
        print(f"  {r['author']} {r['thread_date']}: brush={r.get('brush')!r} notes={r['notes'][:250]!r}")

print()
print("=== EavestheGiant: all his brush strings 2018-2019 mentioning WWBW/Dreamsicle/Creamsicle ===")
ev = [r for r in rows if r['author']=='EavestheGiant']
print("EavestheGiant total rows:", len(ev))
c = Counter(r.get('brush') for r in ev if r.get('brush'))
for s, n in c.most_common(15):
    print(f"  {n}x {s!r}")
