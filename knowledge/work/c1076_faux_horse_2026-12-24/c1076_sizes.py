import json, glob, re, collections
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
ap = collections.Counter(); mag = collections.Counter(); wwbw = collections.Counter()
for f in files:
    data = json.load(open(f))
    for r in data:
        b = r.get('brush') or ''
        if not b or 'faux horse' not in b.lower() and 'fauxhorse' not in b.lower():
            continue
        m = re.search(r'(\d{2})\s*mm', b)
        size = m.group(1) if m else '??'
        yr = (r.get('thread_date') or '')[:4]
        if 'ap shave' in b.lower() or 'apshave' in b.lower():
            ap[(yr, size)] += 1
        elif 'maggard' in b.lower():
            mag[(yr, size)] += 1
        elif 'wild west' in b.lower() or 'wildwest' in b.lower():
            wwbw[(yr, size)] += 1
print('AP Faux Horse (year,size):', dict(sorted(ap.items())))
print('Maggard Faux Horse (year,size):', dict(sorted(mag.items())))
print('WWBW Faux Horse (year,size):', dict(sorted(wwbw.items())))
# first AP 24mm row
for f in files:
    data = json.load(open(f))
    for r in data:
        b = r.get('brush') or ''
        if b and ('ap shave' in b.lower() or 'apshave' in b.lower()) and 'faux horse' in b.lower() and re.search(r'24\s*mm', b):
            print('FIRST AP 24mm:', r.get('thread_date'), r.get('author'), '|', b)
            raise SystemExit
