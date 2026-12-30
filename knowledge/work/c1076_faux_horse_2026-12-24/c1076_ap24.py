import json, glob, re
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
for f in files:
    data = json.load(open(f))
    for r in data:
        b = r.get('brush') or ''
        if b and ('ap shave' in b.lower() or 'apshave' in b.lower()) and 'faux horse' in b.lower() and re.search(r'24\s*mm', b):
            print(r.get('thread_date'), r.get('author'), '|', b)
