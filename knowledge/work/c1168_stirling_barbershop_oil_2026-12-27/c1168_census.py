import json, glob, re, os

files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
FIELDS = ['razor','blade','brush','soap','preshave','aftershave','fragrance','bowl','other','notes']
pat_barber_oil = re.compile(r'barbershop.{0,20}\boil\b|\boil\b.{0,20}barbershop', re.I)
pat_oil = re.compile(r'\boil\b', re.I)
pat_stirling = re.compile(r'stirling', re.I)

total = 0
barber_oil_rows = []
stirling_oil_rows = []
jaded_rows = []
for fn in files:
    with open(fn) as f: data = json.load(f)
    yr = os.path.basename(fn)
    for r in data:
        total += 1
        blob = ' | '.join(str(r.get(k) or '') for k in FIELDS)
        if pat_barber_oil.search(blob):
            barber_oil_rows.append((yr, r.get('thread_date'), r.get('author'), {k: r.get(k) for k in FIELDS if r.get(k) and pat_barber_oil.search(str(r.get(k)))}))
        if pat_stirling.search(blob) and pat_oil.search(blob):
            stirling_oil_rows.append((yr, r.get('thread_date'), r.get('author'), {k: r.get(k) for k in FIELDS if r.get(k) and (pat_stirling.search(str(r.get(k))) or pat_oil.search(str(r.get(k))))}))
        if r.get('author') == 'jadedfaith7' and r.get('thread_date') == '2026-04-30':
            jaded_rows.append(r)

print(f'TOTAL ROWS: {total} across {len(files)} files')
print(f'\n== BARBERSHOP+OIL rows: {len(barber_oil_rows)} ==')
for yr, d, a, flds in barber_oil_rows:
    print(f'{yr} {d} {a}: {json.dumps(flds)}')
print(f'\n== STIRLING+OIL rows: {len(stirling_oil_rows)} ==')
for yr, d, a, flds in stirling_oil_rows:
    print(f'{yr} {d} {a}: {json.dumps(flds)}')
print(f'\n== jadedfaith7 2026-04-30 rows: {len(jaded_rows)} ==')
for r in jaded_rows:
    print(json.dumps(r, indent=1))
