#!/usr/bin/env python3
"""(807) SBS name-extraction completeness re-check.
Differences from census2 (z_sbs_census2_2026-12-15.py):
 1. html.unescape() the brush field FIRST (census2 missed &quot;-quoted
    names: Kindergarden undercounted, Ogallala missed entirely).
 2. Match SBS brand token too (r'\\bsbs\\b'), not only 'summer break'.
 3. Curly quotes included.
 4. Diff against the 76-name list (z_sbs_names_2026-12-15.json + Berwyn).
 5. Dump ALL unparsed SBS brush strings for eyeballing.
Also: (799) GP rows + notes dump; (804) virtue-word scan of the name list.
"""
import json, glob, re, collections, html

FILES = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
PAT = re.compile(r'summer\s*break|\bsbs\b', re.I)
SKIP = {'soaps', 'soap', 'handle', 'brush', 'shaving', 'the', 'a', 'an', 'w/', 'w', 'with', 'x', '-', '&', 'and'}
KNOT = re.compile(r'^(B\d+[a-z]?|B9A|B10|B11|B15|B16|DG|\d+mm|mm|Maggard|AP|APS|APSC|TurnNShave|TnS|Zenith|Griffith|Omega|Declaration|Grooming|Synbad|Timberwolf|G5C|V8|SHD|Silvertip|Boar|Badger|Synthetic|Fan|Bulb|MiG|Tip|Quartermoon|Shoat|Big|Cypress|Knight|High|Mountain|HD|Unbleached|Bleached)', re.I)

prev = json.load(open('/home/hatch/workspace/sotd/knowledge/work/z_sbs_names_2026-12-15.json'))
prev_names = set(prev.keys()) | {'Berwyn'}

name_rows = collections.defaultdict(lambda: {'rows': 0, 'authors': set(), 'dates': [], 'strings': collections.Counter()})
unparsed = collections.Counter()
gp_rows = []
total_sbs = 0
for f in FILES:
    d = json.load(open(f))
    for r in d:
        b_raw = r.get('brush') or ''
        b = html.unescape(b_raw)
        if not PAT.search(b):
            continue
        total_sbs += 1
        author = r.get('author', '')
        date = r.get('thread_date', '')
        if re.search(r'\bGP\b', b):
            gp_rows.append({'date': date, 'author': author, 'brush': b, 'notes': (r.get('notes') or '')[:400]})
        qs = re.findall(r'"([^"]+)"', b)
        qs += re.findall(r'\u201c([^\u201d]+)\u201d', b)
        qs += re.findall(r"'([^']+)'", b)
        qs += re.findall(r'\*([^*]+)\*', b)
        got = None
        for q in qs:
            q = q.strip()
            if q and len(q) <= 30 and not re.search(r'(http|mm|Maggard|TurnNShave|Declaration)', q, re.I):
                got = q
                break
        if got is None:
            m = re.search(r'(?:summer\s*break(?:\s*soaps?)?|\bsbs\b)\s*[-–—]?\s*"?([A-Z][A-Za-z\'\-]{1,20})', b)
            if m:
                tok = m.group(1)
                if tok.lower() not in SKIP and not KNOT.match(tok):
                    got = tok
        if got is None:
            m = re.search(r'(?:summer\s*break(?:\s*soaps?)?|\bsbs\b)\s+([A-Za-z][A-Za-z\'\-]{1,20})', b, re.I)
            if m:
                tok = m.group(1)
                if tok.lower() not in SKIP and not KNOT.match(tok):
                    got = tok
        if got:
            key = got.strip().strip('*').strip()
            name_rows[key]['rows'] += 1
            name_rows[key]['authors'].add(author)
            name_rows[key]['dates'].append(date)
            name_rows[key]['strings'][b] += 1
        else:
            unparsed[b] += 1

print(f"SBS brush-field rows (summer break|SBS): {total_sbs}")
print(f"names extracted: {len(name_rows)}")
new = {k: v for k, v in name_rows.items() if k not in prev_names}
print(f"\nNEW names vs 76-name list: {len(new)}")
for k, v in sorted(new.items(), key=lambda kv: -kv[1]['rows']):
    ds = sorted(v['dates'])
    print(f"  {v['rows']:4d} rows  {len(v['authors']):2d} authors  {ds[0]} -> {ds[-1]}  | {k} | {sorted(v['authors'])}")
    for s, c in v['strings'].most_common(3):
        print(f"        {c}x {s[:160]}")

print(f"\nGP rows: {len(gp_rows)}")
for g in gp_rows[:12]:
    print(f"  {g['date']} {g['author']}: {g['brush'][:150]}")
    if g['notes']:
        print(f"      notes: {g['notes'][:300]}")

print(f"\nunparsed SBS strings: {len(unparsed)} distinct, {sum(unparsed.values())} rows")
for s, c in unparsed.most_common(40):
    print(f"  {c:4d}  {s[:180]}")

# (804) virtue-word scan over the full name list
VIRTUES = {'confidence','courage','honesty','patience','gratitude','serenity','empathy','optimism','compassion','authenticity','resilience','joy','connection','kindness','humility','generosity','integrity','faith','hope','love','peace','trust','loyalty','wisdom','strength','determination','perseverance','discipline'}
allnames = set(name_rows) | prev_names
print("\n(804) virtue words among SBS handle names:")
for n in sorted(allnames):
    if n.lower() in VIRTUES:
        print(f"  {n}")

json.dump({k: {'rows': v['rows'], 'authors': sorted(v['authors']), 'first': min(v['dates']), 'last': max(v['dates'])} for k, v in name_rows.items()},
          open('/home/hatch/workspace/sotd/knowledge/work/z_sbs_census3_2026-12-15.json', 'w'), indent=1)
json.dump(gp_rows, open('/home/hatch/workspace/sotd/knowledge/work/z_sbs_gp_rows_2026-12-15.json', 'w'), indent=1)
