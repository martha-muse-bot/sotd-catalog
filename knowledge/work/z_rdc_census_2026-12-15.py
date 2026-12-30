#!/usr/bin/env python3
"""(791) Rad Dinosaur colorway-name census.
Brush-field rows mentioning Rad Dinosaur (any spelling) across the full
corpus; extract quoted names + dash-separated name tokens; count rows and
authors per name. Output JSON + text summary.
"""
import json, glob, re, collections, sys

FILES = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
PAT = re.compile(r'rad\s*dino', re.I)

rows = []
for f in FILES:
    d = json.load(open(f))
    for r in d:
        b = r.get('brush') or ''
        if PAT.search(b):
            rows.append((r.get('thread_date',''), r.get('author',''), b, r.get('notes') or ''))

print(f"RDC brush-field rows: {len(rows)}")
authors = collections.Counter(a for _, a, _, _ in rows)
print(f"authors: {len(authors)}")

# quoted names
quoted = collections.defaultdict(lambda: {'rows': 0, 'authors': set(), 'dates': []})
unquoted_name = collections.defaultdict(lambda: {'rows': 0, 'authors': set(), 'dates': []})
for date, author, b, notes in rows:
    for q in re.findall(r'"([^"]+)"', b):
        q = q.strip()
        quoted[q]['rows'] += 1
        quoted[q]['authors'].add(author)
        quoted[q]['dates'].append(date)
    # dash-separated token after the maker name, e.g. "Rad Dinosaur Creations - Tattoo - 26mm"
    m = re.search(r'rad\s*dino\w*\s*(?:creations)?\s*[-–—]\s*([A-Za-z0-9][^|\-–—]{0,40})', b, re.I)
    if m:
        tok = m.group(1).strip()
        tok = re.sub(r'\s*(26|24|28|30|25|27|22|23|31|32)mm.*$', '', tok).strip()
        tok = re.sub(r'\s*(with|w/|w$).*$', '', tok).strip()
        if tok and '"' not in tok:
            unquoted_name[tok]['rows'] += 1
            unquoted_name[tok]['authors'].add(author)
            unquoted_name[tok]['dates'].append(date)

def show(title, d):
    print(f"\n== {title} ({len(d)}) ==")
    for k, v in sorted(d.items(), key=lambda kv: -kv[1]['rows']):
        ds = sorted(v['dates'])
        print(f"{v['rows']:4d} rows  {len(v['authors']):2d} authors  {ds[0] if ds else '?'} -> {ds[-1] if ds else '?'}  | {k} | authors: {sorted(v['authors'])}")

show('QUOTED names', quoted)
show('DASH-SEPARATED name tokens (no quotes)', unquoted_name)

# distinct brush strings
strs = collections.Counter(b for _, _, b, _ in rows)
print(f"\ndistinct brush strings: {len(strs)}")
for s, c in strs.most_common(60):
    print(f"{c:4d}  {s}")

# save raw
out = {'rows': len(rows), 'authors': len(authors),
       'quoted': {k: {'rows': v['rows'], 'authors': sorted(v['authors']), 'first': min(v['dates']), 'last': max(v['dates'])} for k, v in quoted.items()},
       'dash': {k: {'rows': v['rows'], 'authors': sorted(v['authors']), 'first': min(v['dates']), 'last': max(v['dates'])} for k, v in unquoted_name.items()},
       'strings': {s: c for s, c in strs.most_common(200)}}
json.dump(out, open('/home/hatch/workspace/sotd/knowledge/work/c791_rdc_colorway_census_2026-12-15.json', 'w'), indent=1)
print("\nsaved c791_rdc_colorway_census_2026-12-15.json")
