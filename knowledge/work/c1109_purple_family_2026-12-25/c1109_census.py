import json, glob, re, collections
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
FIELDS = ['brush','razor','blade','soap','aftershave','fragrance','preshave','bowl','other']
pats = {
 'geode': re.compile(r'amethyst\s+geode', re.I),
 'realm': re.compile(r'amethyst\s+realm', re.I),
 'amethyst_water': re.compile(r'amethyst\s+water', re.I),
 'bare_amethyst': re.compile(r'\bamethyst\b', re.I),
}
rows = collections.defaultdict(list)
total = 0
for f in files:
    data = json.load(open(f))
    for r in data:
        total += 1
        for fld in FIELDS:
            v = r.get(fld)
            if not isinstance(v, str): continue
            for k, p in pats.items():
                if p.search(v):
                    rows[k].append((r.get('date','?'), r.get('author','?'), fld, v[:160]))
print('total rows:', total)
for k in pats:
    rs = rows[k]
    authors = collections.Counter(a for _,a,_,_ in rs)
    print(f'--- {k}: {len(rs)} hits, {len(authors)} authors')
    for d,a,fld,v in rs[:12]:
        print('   ', d, a, fld, '|', v)
    if len(rs) > 12:
        print('    ... and', len(rs)-12, 'more')
