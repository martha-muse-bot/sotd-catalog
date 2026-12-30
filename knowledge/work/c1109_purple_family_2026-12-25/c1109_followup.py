import json, glob, re, collections
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
FIELDS = ['brush','razor','blade','soap','aftershave','fragrance','preshave','bowl','other']
ww = re.compile(r'wild\s*west|wwbw|derek\s*wheeler', re.I)
am = re.compile(r'\bamethyst\b', re.I)
ww_rows=[]; other_examples=collections.Counter()
total=0
for f in files:
    for r in json.load(open(f)):
        total+=1
        for fld in FIELDS:
            v=r.get(fld)
            if isinstance(v,str) and am.search(v):
                if ww.search(v): ww_rows.append((r.get('date'),r.get('author'),fld,v[:160]))
                else: other_examples[v[:80]]+=1
print('total rows', total)
print('WWBW-qualified amethyst rows:', len(ww_rows))
for x in ww_rows[:5]: print('  ', x)
print('top non-WWBW amethyst strings:')
for s,c in other_examples.most_common(12): print(f'  {c:4d}  {s}')
