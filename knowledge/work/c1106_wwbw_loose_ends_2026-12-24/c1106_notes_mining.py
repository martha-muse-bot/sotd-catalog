import json, glob, re
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
new = [r for r in rows if str(r.get('thread_date','')) >= '2026-12-18']
print('rows >= 2026-12-18:', len(new))
pats = ['formerly','used to be','rebrand','renamed','now called','aka','same as','bought out','closed','discontinued','no longer','out of business','shut down','folded','successor']
hits = []
for r in new:
    notes = str(r.get('notes') or '')
    for p in pats:
        if p in notes.lower():
            hits.append((r.get('thread_date'), r.get('author'), p, notes[:220].replace('\n',' ')))
            break
print('pattern hits:', len(hits))
for h in hits: print(h)
# also TFS 75th/80th any-field check for (471)/(479) completeness
for pat in ['75th','80th']:
    h = [r for r in rows if pat in json.dumps(r).lower() and 'tfs' in json.dumps(r).lower()]
    print(f'TFS {pat} any-field rows:', len(h))
