import json, glob, re
# (c4-narrow-172) widen: Mar-Apr 2025 + B_S80's own posts May-Jun 2025.
pat = re.compile(r'discontinu|no more|retir|axe|meme|notice|announc', re.I)
rows = []
for f in sorted(glob.glob('sotd_*_full.json')):
    with open(f) as fh:
        data = json.load(fh)
    for r in data:
        d = str(r.get('thread_date',''))
        blob = ' '.join(str(r.get(k,'')) for k in ('soap','aftershave','fragrance','notes','other'))
        if 'indigo' not in blob.lower():
            continue
        if ('2025-03-01' <= d <= '2025-04-30') and pat.search(blob):
            rows.append((d, r.get('author'), {k: r.get(k) for k in ('soap','aftershave','fragrance','notes') if r.get(k) and ('indigo' in str(r.get(k)).lower() or pat.search(str(r.get(k))))}))
        if r.get('author') == 'B_S80' and '2025-05-20' <= d <= '2025-06-15' and 'indigo' in blob.lower():
            rows.append((d, 'B_S80*', {k: r.get(k) for k in ('soap','aftershave','fragrance','notes') if r.get(k) and 'indigo' in str(r.get(k)).lower()}))
print(len(rows), 'rows')
for d, a, fields in sorted(rows):
    print(d, '|', a, '|', fields)
