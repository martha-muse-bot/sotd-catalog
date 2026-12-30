#!/usr/bin/env python3
"""(807) SBS name census, pass 3b — CORRECTED extraction.
Fixes the census2/census3 bare-token bug: bare regex #1 lacked re.I
(capital-'Summer Break' never matched), and regex #2 returned only the
first token (often 'Soaps' itself, skipped) without scanning further.
This pass: html.unescape, brand tokens summer break|SBS, quoted names
(straight/curly/single/star), then finditer over bare tokens taking the
first non-SKIP/non-KNOT token. Output: definitive name list + diff vs
the 76-name baseline (+ Joy from the dash scan).
"""
import json, glob, re, collections, html

FILES = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
PAT = re.compile(r'summer\s*break|\bsbs\b', re.I)
SKIP = {'soaps', 'soap', 'handle', 'brush', 'shaving', 'the', 'a', 'an', 'w/', 'w', 'with', 'x', '-', '&', 'and', 'loan', 'on', 'from'}
KNOT = re.compile(r'^(B\d+[a-z]?|B9A|DG|\d+mm|mm|Maggard|AP|APS|APSC|TurnNShave|TnS|Zenith|Griffith|Omega|Declaration|Grooming|Synbad|Timberwolf|G5C|V\d|SHD|Silvertip|Boar|Badger|Synthetic|Fan|Bulb|MiG|Tip|Quartermoon|Shoat|Big|Cypress|Knight|High|Mountain|HD|Unbleached|Bleached|Boti|Odin)', re.I)

name_rows = collections.defaultdict(lambda: {'rows': 0, 'authors': set(), 'dates': [], 'strings': collections.Counter()})
unparsed = collections.Counter()
total = 0
for f in FILES:
    d = json.load(open(f))
    for r in d:
        b_raw = r.get('brush') or ''
        b = html.unescape(b_raw)
        if not PAT.search(b):
            continue
        total += 1
        author = r.get('author', '')
        date = r.get('thread_date', '')
        qs = re.findall(r'"([^"]+)"', b)
        qs += re.findall(r'\u201c([^\u201d]+)\u201d', b)
        qs += re.findall(r"'([^']+)'", b)
        qs += re.findall(r'\*([^*]+)\*', b)
        got = None
        for q in qs:
            q = q.strip()
            if q and len(q) <= 30 and not re.search(r'(http|mm|Maggard|TurnNShave|Declaration|imgur)', q, re.I):
                got = q
                break
        if got is None:
            # bare tokens after the brand: scan ALL matches, first non-skip wins
            for m in re.finditer(r'(?:summer\s*break(?:\s*soaps?)?|\bsbs\b)\W*([A-Za-z][A-Za-z\'\-]{1,20})', b, re.I):
                tok = m.group(1)
                if tok.lower() not in SKIP and not KNOT.match(tok):
                    got = tok
                    break
        if got:
            key = got.strip().strip('*').strip()
            name_rows[key]['rows'] += 1
            name_rows[key]['authors'].add(author)
            name_rows[key]['dates'].append(date)
            name_rows[key]['strings'][b] += 1
        else:
            unparsed[b] += 1

prev = json.load(open('/home/hatch/workspace/sotd/knowledge/work/z_sbs_names_2026-12-15.json'))
baseline = set(prev.keys()) | {'Ogallala', 'Gresham', 'Berwyn'}
new = {k: v for k, v in name_rows.items() if k not in baseline}
missing = baseline - set(name_rows.keys())
print(f"SBS brush-field rows: {total}")
print(f"names extracted (corrected): {len(name_rows)}")
print(f"\nNEW vs 76-name baseline: {len(new)}")
for k, v in sorted(new.items(), key=lambda kv: -kv[1]['rows']):
    ds = sorted(v['dates'])
    print(f"  {v['rows']:4d} rows  {len(v['authors']):2d} authors  {ds[0]} -> {ds[-1]}  | {k} | {sorted(v['authors'])}")
print(f"\nbaseline names NOT re-extracted: {sorted(missing)}")
print(f"\nunparsed: {len(unparsed)} distinct, {sum(unparsed.values())} rows")
json.dump({k: {'rows': v['rows'], 'authors': sorted(v['authors']), 'first': min(v['dates']), 'last': max(v['dates'])} for k, v in name_rows.items()},
          open('/home/hatch/workspace/sotd/knowledge/work/z_sbs_names3b_2026-12-15.json', 'w'), indent=1)
