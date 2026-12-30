import json, glob, re, collections
# (388): do any post-Jul-2026 SOTD notes narrate the Stirling oil formula change?
# Scan notes fields for stirling+oil rows and for formula-change language.
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
rows = []
for f in files:
    d = json.load(open(f))
    items = d if isinstance(d, list) else d.get('rows', d.get('data', []))
    rows.extend(items)
print('corpus rows:', len(rows))
def fields(r):
    return {k: (v or '') for k, v in r.items()}
pat_oil = re.compile(r'stirling', re.I)
pat_change = re.compile(r'reformulat|new formula|changed the|different formula|argan|pumpkin|babassu|lecithin|panthenol|silk protein|optiphen', re.I)
hits = []
for r in rows:
    vals = ' | '.join(str(v) for v in r.values())
    if 'stirling' in vals.lower() and 'oil' in vals.lower():
        note = str(r.get('notes','') or r.get('note','') or '')
        if pat_change.search(note):
            hits.append(r)
print('stirling+oil rows with formula-change language in notes:', len(hits))
for r in hits:
    print(json.dumps({k: r.get(k) for k in ('date','thread_date','author','soap','aftershave','notes') if k in r}, ensure_ascii=False)[:600])
# also: count stirling oil rows by year, and any notes mentioning oil formula at all (broader: 'oil' + 'formula')
broad = [r for r in rows if 'stirling' in ' | '.join(str(v) for v in r.values()).lower() and re.search(r'oil.{0,60}formula|formula.{0,60}oil', str(r.get('notes','') or ''), re.I)]
print('broader oil+formula notes rows:', len(broad))
for r in broad[:20]:
    print(json.dumps({k: r.get(k) for k in ('date','thread_date','author','notes') if k in r}, ensure_ascii=False)[:500])
