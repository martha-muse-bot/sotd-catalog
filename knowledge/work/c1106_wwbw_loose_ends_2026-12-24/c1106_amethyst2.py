import json, glob, re
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
am = [r for r in rows if 'amethyst water' in str(r.get('brush','')).lower()]
am.sort(key=lambda r: r.get('thread_date',''))
for r in am:
    imgs = re.findall(r'https?://i\.imgur\.com/[A-Za-z0-9]+\.(?:jpg|jpeg|png)', json.dumps(r))
    print(r.get('thread_date'), '|', r.get('brush'), '|', imgs[0] if imgs else 'NO IMGUR')
