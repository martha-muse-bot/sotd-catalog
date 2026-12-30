import json, glob, re, collections
FIELDS=['razor','blade','brush','soap','preshave','aftershave','fragrance','bowl','other']
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print('total rows', len(rows))
targets={'GOAT':re.compile(r'\bGOAT\b',re.I),'EZ1':re.compile(r'\bEZ1\b',re.I),
 'T8':re.compile(r'\bTrowell\b.*\bT8\b|\bT8\b',re.I),'RSC':re.compile(r'\bRSC\b'),
 'PBJ':re.compile(r'\bPBJ\b'),'SB-129':re.compile(r'SB-129'),'CHH':re.compile(r'\bCHH\b'),
 'GPDG':re.compile(r'\bGPDG\b'),'BFM':re.compile(r'\bBFM\b'),'SHD2':re.compile(r'SHD2'),
 'FYP':re.compile(r'\bFYP\b'),'BLS3':re.compile(r'\bBLS3\b')}
for name,pat in targets.items():
    hits=[r for r in rows if any(isinstance(r.get(f),str) and pat.search(r.get(f)) for f in FIELDS)]
    auths=collections.Counter(r.get('author') for r in hits)
    dates=[r.get('thread_date') for r in hits if r.get('thread_date')]
    print(f"{name}: {len(hits)} rows / {len(auths)} authors / {min(dates) if dates else '-'} -> {max(dates) if dates else '-'} / top authors {auths.most_common(3)}")
    # notes mentioning the token
    nh=[r for r in rows if isinstance(r.get('notes'),str) and pat.search(r.get('notes') or '')]
    print(f"   notes-field hits: {len(nh)}")
    for r in hits[:2]:
        for f in FIELDS:
            v=r.get(f)
            if isinstance(v,str) and pat.search(v): print('   ', f, '|', v[:130], '|', r.get('author'), r.get('thread_date'))
# SB-129 in live Stirling feed?
feed=json.load(open('stirlingsoap_products_2026-12-15_07.json'))
sb=[p['title'] for p in feed['products'] if 'SB-' in p['title'] or '129' in p['title']]
print('Stirling live feed SB-/129 titles:', sb)
d503=[p['title'] for p in feed['products'] if p['title'].startswith('D-')]
print('Stirling live feed D- titles:', d503[:10])
