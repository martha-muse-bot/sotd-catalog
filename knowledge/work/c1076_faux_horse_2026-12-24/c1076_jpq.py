import json, glob, re, collections
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
for author in ('jpq3366','wyze0ne'):
    print('=====', author)
    for f in files:
        data = json.load(open(f))
        for r in data:
            if r.get('author') == author:
                b = r.get('brush') or ''
                if b:
                    print(r.get('thread_date'), '|', b)
