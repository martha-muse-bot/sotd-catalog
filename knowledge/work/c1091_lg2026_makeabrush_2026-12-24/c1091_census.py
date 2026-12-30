import json, glob, re, collections
rows=[]
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(f) as fh:
        rows.extend(json.load(fh))
print("rows:", len(rows))
dates=[r.get('thread_date','') for r in rows if r.get('thread_date')]
print("max thread_date:", max(dates))
def flat(r):
    parts=[]
    for k,v in r.items():
        if isinstance(v,str): parts.append(v)
    return ' | '.join(parts)
lg=[r for r in rows if 'lather games' in flat(r).lower()]
print("rows mentioning 'lather games':", len(lg))
mab=[r for r in lg if 'make a brush' in flat(r).lower()]
print("rows mentioning 'make a brush':", len(mab))
for r in mab:
    print(r.get('thread_date'), r.get('author'), '| BRUSH:', (r.get('brush') or ''), '| NOTES:', (r.get('notes') or '')[:300].replace('\n',' / '))
# all 2026 expoqeteer rows
ex=[r for r in rows if r.get('author')=='expoqeteer']
print("expoqeteer rows total:", len(ex))
for r in sorted(ex, key=lambda x: x.get('thread_date','')):
    if '2026' in (r.get('thread_date') or ''):
        print(r.get('thread_date'), '| BRUSH:', (r.get('brush') or ''), '| NOTES:', (r.get('notes') or '')[:250].replace('\n',' / '))
