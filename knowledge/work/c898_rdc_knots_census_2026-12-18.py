import json, re, collections
rows = json.load(open('../../sotd_2016-2026_full.json')) if False else None
import glob
allrows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    d = json.load(open(f))
    allrows.extend(d)
print('corpus rows:', len(allrows), 'max thread_date:', max(r.get('thread_date','') for r in allrows))
# brush-field rows mentioning RDC knots
pats = {
 'high mountain rex': re.compile(r'high mountain rex', re.I),
 'rex silvertip': re.compile(r'\brex silvertip\b', re.I),
 'raptor': re.compile(r'\braptor\b', re.I),
 'dinoboar': re.compile(r'dinoboar', re.I),
 'brontoboar': re.compile(r'brontoboar', re.I),
 'black boarty': re.compile(r'black boarty', re.I),
 'manchuridon': re.compile(r'manchuridon', re.I),
 'manchurion': re.compile(r'manchurion', re.I),
}
for name, pat in pats.items():
    hits = [r for r in allrows if pat.search((r.get('brush') or '') + ' ' + (r.get('notes') or ''))]
    # brush-field only
    bhits = [r for r in allrows if pat.search(r.get('brush') or '')]
    authors = sorted(set(r.get('author','') for r in bhits))
    print(f"{name}: brush-field {len(bhits)} rows / {len(authors)} authors; all-field {len(hits)}")
    # first/last
    if bhits:
        ds = sorted(r.get('thread_date','') for r in bhits)
        print(f"   range {ds[0]} -> {ds[-1]}; top authors: {collections.Counter(r.get('author','') for r in bhits).most_common(5)}")
# Raptor outside RDC strings?
rrows = [r for r in allrows if re.search(r'\braptor\b', r.get('brush') or '', re.I)]
nonrdc = [r for r in rrows if 'rad dino' not in (r.get('brush') or '').lower() and 'rad dino' not in (r.get('notes') or '').lower() and 'rdc' not in (r.get('brush') or '').lower()]
print('raptor brush rows total:', len(rrows), 'non-RDC-context:', len(nonrdc))
for r in nonrdc[:10]:
    print('  NONRDC:', r.get('thread_date'), r.get('author'), '|', (r.get('brush') or '')[:120])
# DinoBoar outside RDC?
drows = [r for r in allrows if re.search(r'dinoboar', (r.get('brush') or ''), re.I)]
print('dinoboar brush rows:', len(drows), 'authors:', len(set(r.get('author','') for r in drows)))
# sizes for Raptor / HMR / DinoBoar
for name, pat in [('raptor', pats['raptor']), ('hmr', pats['high mountain rex']), ('dinoboar', pats['dinoboar'])]:
    sizes = collections.Counter()
    for r in allrows:
        b = r.get('brush') or ''
        if pat.search(b):
            for m in re.findall(r'(\d{2})mm', b):
                sizes[m]+=1
    print(name, 'sizes mm:', dict(sizes))
