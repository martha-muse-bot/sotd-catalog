import json, glob, re
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print("corpus:", len(rows), "max date:", max(r.get('thread_date','') for r in rows))
# (228) Norse Viking / Relic field-level
fields = ['soap','aftershave','razor','blade','brush','fragrance']
for term in ['relic', 'norse viking']:
    hits = [r for r in rows if any(term in str(r.get(f,'') or '').lower() for f in fields)]
    print(f"field-level '{term}':", len(hits))
    for r in hits[:5]:
        print('  ', r.get('thread_date'), r.get('author'), '|', {f: r.get(f) for f in fields if term in str(r.get(f,'') or '').lower()})
# notes mining slice >= 2026-11-19
pats = re.compile(r'formerly|used to be|rebrand|now called|\baka\b|same as|bought out|closed|discontinued|renamed|previously', re.I)
slice_rows = [r for r in rows if r.get('thread_date','') >= '2026-11-19']
print("slice >= 2026-11-19 rows:", len(slice_rows))
hits = [r for r in slice_rows if pats.search(str(r.get('notes','')))]
print("pattern hits:", len(hits))
for r in hits:
    print(r.get('thread_date'), r.get('author'), '|', str(r.get('notes',''))[:300].replace('\n',' '))
