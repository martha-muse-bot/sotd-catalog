import json, glob, re, collections
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json'))
# 1. Stirling-qualified SB/D codes in soap/aftershave/fragrance fields
codes = collections.Counter(); examples = {}
pat = re.compile(r'\b([SD]B?[- ]?\d{1,3})\b', re.I)
for f in files:
    data = json.load(open(f))
    for r in data:
        for fld in ('soap','aftershave','fragrance'):
            v = str(r.get(fld,'') or '')
            if 'stirling' not in v.lower(): continue
            for m in pat.findall(v):
                c = m.upper().replace(' ','-')
                codes[c]+=1
                examples.setdefault(c, (f[-12:-8], r.get('author'), v[:160]))
print('Stirling-field codes:', dict(codes))
for c in sorted(codes): print(c, codes[c], examples[c])
# 2. per-file-year rows for the three genuine codes
for pat2 in [r'D-?503', r'SB-?129', r'D-?505']:
    per = collections.Counter(); authors=set()
    for f in files:
        data=json.load(open(f))
        for r in data:
            hit=False
            for fld in ('soap','aftershave','fragrance'):
                v=str(r.get(fld,'') or '')
                if 'stirling' in v.lower() and re.search(pat2, v, re.I): hit=True; break
            if hit: per[f[-12:-8]]+=1; authors.add(r.get('author'))
    print(pat2, dict(sorted(per.items())), 'authors:', len(authors))
# 3. SB-68 context (razor-code check)
n=0
for f in files:
    data=json.load(open(f))
    for r in data:
        blob=' | '.join(str(r.get(k,'') or '') for k in ('soap','aftershave','fragrance','razor'))
        if 'stirling' in blob.lower() and re.search(r'SB-?68', blob, re.I):
            n+=1
            if n<=3: print('SB68:', f[-12:-8], r.get('author'), blob[:220])
print('SB68 total in Stirling rows:', n)
