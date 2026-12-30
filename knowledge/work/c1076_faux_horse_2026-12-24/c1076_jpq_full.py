import json, glob
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
for f in files:
    data = json.load(open(f))
    for r in data:
        if r.get('author') == 'jpq3366' and 'faux horse' in (r.get('brush') or '').lower():
            print('=====', r.get('thread_date'), r.get('thread_id'))
            for k, v in r.items():
                print(' ', k, '=', repr(v)[:600])
