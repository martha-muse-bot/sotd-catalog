#!/usr/bin/env python3
"""(1030) part 2: distinct raw strings for the noisy clusters, so pours can be
classified by reading the actual strings, not the stripper's guess."""
import json, glob, re, collections, html

DG = re.compile(r'declaration|\bDG\b|jefferson|jeffington|jeffo|washington|chat', re.I)
B14 = re.compile(r'\bB14\b')
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json')):
    data = json.load(open(f))
    entries = data if isinstance(data, list) else data.get('entries', data.get('posts', []))
    for e in entries:
        b = e.get('brush') or ''
        if B14.search(b) and DG.search(b):
            rows.append((e.get('thread_date') or '', e.get('author') or '', html.unescape(b)))

def show(title, pred, limit=60):
    sel = [(d, a, b) for d, a, b in rows if pred(b)]
    print(f"=== {title}: {len(sel)} rows ===")
    c = collections.Counter(b for _, _, b in sel)
    for s, n in c.most_common(limit):
        aus = sorted({a for _, a, b in sel if b == s})
        print(f"  {n:4d}  {aus}  {s!r}")
    print()

show("Dogwood-mentioning", lambda b: 'dogwood' in b.lower())
show("Artisan/Artist Choice incl AC", lambda b: re.search(r'artisan|artist|\bAC\b', b))
show("Know It All incl variants", lambda b: re.search(r'know it all|it all', b, re.I))
show("Mammoth Yellow Label", lambda b: 'mammoth' in b.lower() or 'yellow label' in b.lower())
show("Nebula", lambda b: 'nebula' in b.lower())
show("Washo / Randy Watson", lambda b: 'washo' in b.lower() or 'randy watson' in b.lower())
show("Envy", lambda b: 'envy' in b.lower())
show("Vast / Vastness / Illusive", lambda b: re.search(r'vast|illus', b, re.I))
show("bare-ish: no pour token", lambda b: re.search(r'(?i)^(declaration grooming|declaration|\s*DG\s*)?\s*B14\s+(jefferson|jeffington|jeffo|washington)?\s*(badger|28mm|26mm)?\s*$', b.strip()))
