import json, glob, re
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(f) as fh: rows.extend(json.load(fh))
# djundjila June 2021 (Lather Games 2021, 30 days) brush fields
dj=[r for r in rows if r.get('author')=='djundjila']
print("djundjila rows total:", len(dj))
jun21=[r for r in dj if (r.get('thread_date') or '').startswith('2021-06')]
print("djundjila June 2021 rows:", len(jun21))
for r in sorted(jun21, key=lambda x: x.get('thread_date','')):
    print(r.get('thread_date'), '| BRUSH:', (r.get('brush') or '')[:110])
# any djundjila row with clay in brush field
print("--- clay in brush field (any author):")
for r in rows:
    if r.get('brush') and 'clay' in r['brush'].lower():
        print(r.get('thread_date'), r.get('author'), '|', r['brush'][:120])
# Garagebrush / Big Ghostie other rows
print("--- 'Garagebrush' rows:")
for r in rows:
    if r.get('brush') and 'garagebrush' in r['brush'].lower():
        print(r.get('thread_date'), r.get('author'), '|', r['brush'][:120])
print("--- 'Big Ghostie' rows:")
for r in rows:
    if r.get('brush') and 'ghostie' in r['brush'].lower():
        print(r.get('thread_date'), r.get('author'), '|', r['brush'][:120])
print("--- 'Pine & Twine' / 'Fugly Brush' / 'Lemon Squeezer' / 'Darth Maul Saber' / 'Dirty Harry' brush rows:")
for r in rows:
    b=(r.get('brush') or '').lower()
    if any(s in b for s in ['pine & twine','pine and twine','fugly','lemon squeezer','darth maul','dirty harry']):
        print(r.get('thread_date'), r.get('author'), '|', r['brush'][:120])
