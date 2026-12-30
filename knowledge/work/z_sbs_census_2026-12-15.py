#!/usr/bin/env python3
"""(796) Summer Break Soaps brush-field census.
Brush-field rows mentioning Summer Break Soaps (any spelling) across the
full corpus; extract quoted names + dash-separated name tokens; count rows
and authors per name; flag Nebraska-town-looking names.
"""
import json, glob, re, collections

FILES = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
PAT = re.compile(r'summer\s*break', re.I)

rows = []
for f in FILES:
    d = json.load(open(f))
    for r in d:
        b = r.get('brush') or ''
        if PAT.search(b):
            rows.append((r.get('thread_date', ''), r.get('author', ''), b, r.get('notes') or ''))

print(f"SBS brush-field rows: {len(rows)}")
authors = collections.Counter(a for _, a, _, _ in rows)
print(f"authors: {len(authors)}")

quoted = collections.defaultdict(lambda: {'rows': 0, 'authors': set(), 'dates': []})
dash_name = collections.defaultdict(lambda: {'rows': 0, 'authors': set(), 'dates': []})
for date, author, b, notes in rows:
    for q in re.findall(r'"([^"]+)"', b):
        q = q.strip()
        quoted[q]['rows'] += 1
        quoted[q]['authors'].add(author)
        quoted[q]['dates'].append(date)
    m = re.search(r'summer\s*break(?:\s*soaps?)?\s*[-–—]\s*([A-Za-z0-9][^|\-–—]{0,40})', b, re.I)
    if m:
        tok = m.group(1).strip()
        tok = re.sub(r'\s*(26|24|28|30|25|27|22|23|31|32)mm.*$', '', tok).strip()
        tok = re.sub(r'\s*(with|w/|w$).*$', '', tok).strip()
        if tok and '"' not in tok:
            dash_name[tok]['rows'] += 1
            dash_name[tok]['authors'].add(author)
            dash_name[tok]['dates'].append(date)

def show(title, d):
    print(f"\n== {title} ({len(d)}) ==")
    for k, v in sorted(d.items(), key=lambda kv: -kv[1]['rows']):
        ds = sorted(v['dates'])
        print(f"{v['rows']:4d} rows  {len(v['authors']):2d} authors  {ds[0] if ds else '?'} -> {ds[-1] if ds else '?'}  | {k} | authors: {sorted(v['authors'])}")

show('QUOTED names', quoted)
show('DASH-SEPARATED name tokens (no quotes)', dash_name)

strs = collections.Counter(b for _, _, b, _ in rows)
print(f"\ndistinct brush strings: {len(strs)}")
for s, c in strs.most_common(80):
    print(f"{c:4d}  {s}")

# Nebraska towns list (larger cities/towns)
NE_TOWNS = {'kearney','omaha','lincoln','grand island','hastings','north platte',
 'norfolk','columbus','fremont','scottsbluff','bellevue','papillion','la vista',
 'blair','lexington','alliance','york','mccook','seward','ogallala','sidney',
 'chadron','holdrege','gretna','plattesmouth','schuyler','wayne','fairbury',
 'auburn','wahoo','falls city','aurora','crete','cozad','valentine','o\'neill',
 'broken bow','gothenburg','minden','central city','beatrice','nebraska city',
 'south sioux city','ralston','chalco','omaha','elkhorn','millard','tekamah',
 'david city','stromsburg','osceola','shelby','fullerton','albion','neligh',
 'ord','loxley','anselmo','merna','arnold','callaway','sargent','st. paul',
 'dannebrog','ravenna','wood river','gibbon','shelton','kenesaw','juniata',
 'roseland','bladen','blue hill','red cloud','guide rock','lawrence','nelson',
 'ruskin','deshler','hebron','chester','bruning','carleton','davenport','edgar',
 'clay center','sutton','harvard','glenvil','ayr','deweese','fairfield','shickley',
 'bruning','geneva','strang','milligan','tobias','western','wilber','de witt',
 'swanton','hickman','firth','adams','stering','diller','barneston','liberty',
 'virginia','endicott','jansen','reynolds','carleton','gilead','hubbell','narka',
 'mahaska','munden','republic','scandia','courtland','formoso','mankato','jamestown'}
print("\n== Nebraska-town-looking tokens in quoted/dash names ==")
for d in (quoted, dash_name):
    for k, v in d.items():
        kl = k.lower().strip()
        if kl in NE_TOWNS or any(t in kl for t in ('kearney','omaha','lincoln','hastings','norfolk','fremont','scottsbluff','grand island','north platte','lexington','alliance','york','seward','ogallala','sidney','chadron','holdrege','blair','mccook','valentine','broken bow','gothenburg','minden','beatrice','auburn','wahoo','crete','cozad','aurora','fairbury')):
            print(f"  {v['rows']:4d} rows  {len(v['authors']):2d} authors  | {k}")

# save raw
out = {'rows': len(rows), 'authors': len(authors),
       'quoted': {k: {'rows': v['rows'], 'authors': sorted(v['authors']), 'first': min(v['dates']), 'last': max(v['dates'])} for k, v in quoted.items() if v['dates']},
       'dash': {k: {'rows': v['rows'], 'authors': sorted(v['authors']), 'first': min(v['dates']), 'last': max(v['dates'])} for k, v in dash_name.items() if v['dates']},
       'strings': strs.most_common(200)}
json.dump(out, open('/home/hatch/workspace/sotd/knowledge/work/z_sbs_census_2026-12-15.json', 'w'), indent=1)
print("\nsaved z_sbs_census_2026-12-15.json")
