import json, glob, re, os
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
FIELDS = ['razor','blade','brush','soap','preshave','aftershave','fragrance','bowl','other','notes']
pat_beard = re.compile(r'beard\s*oil', re.I)
pat_stirling = re.compile(r'stirling', re.I)
pat_preshave_oil = re.compile(r'pre[-\s]?shave\s*oil', re.I)

beard_stirling = []
jaded_all = []
fred = []
for fn in files:
    with open(fn) as f: data = json.load(f)
    yr = os.path.basename(fn)
    for r in data:
        blob = ' | '.join(str(r.get(k) or '') for k in FIELDS)
        if pat_beard.search(blob) and pat_stirling.search(blob):
            beard_stirling.append((yr, r.get('thread_date'), r.get('author'), {k: r.get(k) for k in FIELDS if r.get(k) and (pat_beard.search(str(r.get(k))) or pat_stirling.search(str(r.get(k))))}))
        if r.get('author') == 'jadedfaith7':
            jaded_all.append((r.get('thread_date'), {k: r.get(k) for k in FIELDS if r.get(k)}))
        if r.get('author') == 'FredBikes9876' and r.get('thread_date') == '2024-10-20':
            fred.append(r)

print(f'== STIRLING + BEARD OIL rows: {len(beard_stirling)} ==')
for yr, d, a, flds in beard_stirling:
    print(f'{yr} {d} {a}: {json.dumps(flds)}')
print(f'\n== jadedfaith7 ALL rows: {len(jaded_all)} ==')
for d, flds in jaded_all:
    print(f'{d}: {json.dumps(flds)}')
print(f'\n== FredBikes9876 2024-10-20 full row ==')
for r in fred:
    print(json.dumps(r, indent=1))
