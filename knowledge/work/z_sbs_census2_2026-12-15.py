#!/usr/bin/env python3
"""(796) Summer Break Soaps brush-field census, pass 2.
Per-name author counts across all string forms (quoted, dash-separated,
bare tokens). Run after z_sbs_census_2026-12-15.py.
Output: z_sbs_census2_2026-12-15.txt + z_sbs_names_2026-12-15.json
"""
import json, glob, re, collections
FILES = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
PAT = re.compile(r'summer\s*break', re.I)
SKIP = {'soaps', 'soap', 'handle', 'brush', 'shaving', 'the', 'a', 'an', 'w/', 'w', 'with', 'x', '-', '&', 'and'}
KNOT = re.compile(r'^(B\d+[a-z]?|B9A|B10|B11|B15|B16|GP|DG|\d+mm|mm|Maggard|AP|APS|APSC|TurnNShave|TnS|Zenith|Griffith|Omega|Declaration|Grooming|Synbad|Timberwolf|G5C|V8|SHD|Silvertip|Boar|Badger|Synthetic|Fan|Bulb|MiG|Tip|Quartermoon|Shoat|Big|Cypress|Knight|High|Mountain|HD|Unbleached|Bleached)', re.I)
name_rows = collections.defaultdict(lambda: {'rows': 0, 'authors': set(), 'dates': [], 'strings': collections.Counter()})
unparsed = collections.Counter()
for f in FILES:
    d = json.load(open(f))
    for r in d:
        b = r.get('brush') or ''
        if not PAT.search(b):
            continue
        author = r.get('author', '')
        date = r.get('thread_date', '')
        qs = re.findall(r'"([^"]+)"', b)
        qs += re.findall(r"'([^']+)'", b)
        qs += re.findall(r'\*([^*]+)\*', b)
        got = None
        for q in qs:
            q = q.strip()
            if q and len(q) <= 30 and not re.search(r'(http|mm|Maggard|TurnNShave|Declaration)', q, re.I):
                got = q
                break
        if got is None:
            m = re.search(r'summer\s*break(?:\s*soaps?)?\s*[-–—]?\s*"?([A-Z][A-Za-z\'\-]{1,20})', b)
            if m:
                tok = m.group(1)
                if tok.lower() not in SKIP and not KNOT.match(tok):
                    got = tok
        if got is None:
            m = re.search(r'summer\s*break(?:\s*soaps?)?\s+([A-Za-z][A-Za-z\'\-]{1,20})', b, re.I)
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
print(f"names: {len(name_rows)}")
for k, v in sorted(name_rows.items(), key=lambda kv: -kv[1]['rows']):
    ds = sorted(v['dates'])
    print(f"{v['rows']:4d} rows  {len(v['authors']):2d} authors  {ds[0]} -> {ds[-1]}  | {k} | {sorted(v['authors'])}")
print(f"\nunparsed strings: {len(unparsed)} distinct, {sum(unparsed.values())} rows")
for s, c in unparsed.most_common(25):
    print(f"{c:4d}  {s}")
json.dump({k: {'rows': v['rows'], 'authors': sorted(v['authors']), 'first': min(v['dates']), 'last': max(v['dates'])} for k, v in name_rows.items()}, open('/home/hatch/workspace/sotd/knowledge/work/z_sbs_names_2026-12-15.json', 'w'), indent=1)
