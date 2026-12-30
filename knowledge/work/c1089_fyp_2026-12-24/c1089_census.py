#!/usr/bin/env python3
"""c1089: FYP census re-check (782)/(792) — new rows since 2026-12-10, photo URLs, snoo-ting context."""
import json, glob, re, collections

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
print('total rows:', len(rows))
print('max thread_date:', max(r['thread_date'] for r in rows if r.get('thread_date')))

def has_fyp(r):
    for k in ('brush', 'notes', 'other', 'soap', 'razor', 'aftershave', 'fragrance'):
        v = r.get(k)
        if isinstance(v, str) and 'fyp' in v.lower():
            return True
    return False

fyp = [r for r in rows if has_fyp(r)]
print('any-field FYP rows:', len(fyp))
brush_fyp = [r for r in rows if r.get('brush') and 'fyp' in r['brush'].lower()]
print('brush-field FYP rows:', len(brush_fyp))
print('brush-field authors:', collections.Counter(r['author'] for r in brush_fyp))
print('brush-field dates:', sorted(set(r['thread_date'] for r in brush_fyp)))
print('brush-field distinct strings:', collections.Counter(r['brush'] for r in brush_fyp))

# new rows after the prior census cut (2026-12-10)
new = [r for r in brush_fyp if r['thread_date'] > '2026-12-10']
print('brush-field FYP rows after 2026-12-10:', len(new))
for r in new:
    print(' NEW', r['thread_date'], r['author'], '|', r['brush'])

# snoo-ting FYP rows: full detail incl. notes + photo links
st = [r for r in brush_fyp if r['author'] == 'snoo-ting']
print('snoo-ting FYP rows:', len(st))
url_re = re.compile(r'https?://\S+')
for r in sorted(st, key=lambda x: x['thread_date']):
    urls = url_re.findall(r.get('notes') or '')
    print(r['thread_date'], '|', r['brush'], '| notes-len:', len(r.get('notes') or ''), '| urls:', urls)
    if r.get('notes'):
        # print notes text stripped of the SOTD template header
        nt = r['notes']
        print('   NOTES:', nt.replace('\n', ' | ')[:600])

# snoo-ting: any other brush rows mentioning Rad Dinosaur / Rex / FYP-adjacent
rdc = [r for r in rows if r['author'] == 'snoo-ting' and r.get('brush') and ('rad dinosaur' in r['brush'].lower() or 'rex' in r['brush'].lower())]
print('snoo-ting RDC/Rex brush rows:', len(rdc))
print('snoo-ting RDC distinct brush strings:', collections.Counter(r['brush'] for r in rdc))

# any-field FYP rows NOT brush-field (false positives?)
other = [r for r in fyp if r not in brush_fyp]
print('non-brush-field FYP rows:', len(other))
for r in other[:20]:
    for k in ('brush', 'notes', 'other', 'soap', 'razor', 'aftershave', 'fragrance'):
        v = r.get(k)
        if isinstance(v, str) and 'fyp' in v.lower():
            print('  ', r['thread_date'], r['author'], k, ':', str(v)[:200].replace('\n', ' | '))

json.dump([{k: r.get(k) for k in ('author', 'thread_date', 'thread_id', 'brush', 'notes')} for r in st],
          open('/home/hatch/workspace/sotd/knowledge/work/c1089_fyp_2026-12-24/c1089_snooting_fyp_rows.json', 'w'), indent=1)
