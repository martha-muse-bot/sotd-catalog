import json, re, collections, glob
allrows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    allrows.extend(json.load(open(f)))
# 1. Rex Silvertip: adjacent vs both-words
adj = [r for r in allrows if re.search(r'\brex silvertip\b', r.get('brush') or '', re.I)]
both = [r for r in allrows if re.search(r'\brex\b', r.get('brush') or '', re.I) and re.search(r'silvertip', r.get('brush') or '', re.I)]
print('rex silvertip adjacent brush-field:', len(adj), 'authors:', len(set(r.get('author','') for r in adj)))
print('rex+silvertip both-words brush-field:', len(both), 'authors:', len(set(r.get('author','') for r in both)))
# bare rex silvertip excluding high mountain rex
bare = [r for r in adj if 'high mountain' not in (r.get('brush') or '').lower()]
print('adjacent EXCLUDING high-mountain:', len(bare), 'authors:', len(set(r.get('author','') for r in bare)))
bothbare = [r for r in both if 'high mountain' not in (r.get('brush') or '').lower()]
print('both-words EXCLUDING high-mountain:', len(bothbare), 'authors:', len(set(r.get('author','') for r in bothbare)))
# 2. Manchuridon: RDC context?
mrows = [r for r in allrows if re.search(r'manchuridon', r.get('brush') or '', re.I)]
nonrdc = [r for r in mrows if 'rad dino' not in (r.get('brush') or '').lower() and 'raddino' not in (r.get('brush') or '').lower().replace(' ','') and 'rdc' not in (r.get('brush') or '').lower()]
print('manchuridon total:', len(mrows), 'non-RDC-context:', len(nonrdc))
for r in nonrdc[:5]:
    print('  NONRDC:', r.get('thread_date'), r.get('author'), '|', (r.get('brush') or '')[:130])
for r in mrows[:3]:
    print('  SAMPLE:', r.get('thread_date'), r.get('author'), '|', (r.get('brush') or '')[:130])
# 3. whiskyey 2017 raptor row
for r in allrows:
    if r.get('author')=='whiskyey' and re.search(r'raptor', r.get('brush') or '', re.I):
        print('WHISKYEY:', json.dumps(r, indent=1)[:800])
# 4. BrontoBoar / Black Boarty samples (maker-only?)
for pat, name in [(r'brontoboar','brontoboar'), (r'black boarty','black boarty')]:
    rs = [r for r in allrows if re.search(pat, r.get('brush') or '', re.I)]
    print(name, 'sample:', rs[0].get('thread_date'), rs[0].get('author'), '|', (rs[0].get('brush') or '')[:150])
    print('  notes:', (rs[0].get('notes') or '')[:200])
