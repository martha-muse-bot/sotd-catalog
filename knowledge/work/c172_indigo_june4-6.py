import json, glob
rows = []
for f in sorted(glob.glob('sotd_*_full.json')):
    with open(f) as fh:
        data = json.load(fh)
    for r in data:
        d = str(r.get('thread_date',''))
        if not ('2025-06-03' <= d <= '2025-06-06'):
            continue
        blob = ' '.join(str(r.get(k,'')) for k in ('soap','aftershave','fragrance','notes','other'))
        if 'indigo' not in blob.lower():
            continue
        rows.append((d, r.get('author'), {k: r.get(k) for k in ('soap','aftershave','fragrance','notes') if r.get(k) and 'indigo' in str(r.get(k)).lower()}))
print(len(rows), 'Indigo rows Jun 3-6, 2025')
for d, a, fields in sorted(rows):
    print(d, '|', a, '|', fields)
