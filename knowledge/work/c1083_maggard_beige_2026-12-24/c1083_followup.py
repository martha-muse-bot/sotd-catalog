import json
rows=json.load(open('c1083_census_rows.json'))['plisson']+json.load(open('c1083_census_rows.json'))['beige']
def show(pat):
    print('===',pat)
    for r in rows:
        b=(r.get('brush') or '')
        if pat.lower() in b.lower():
            print(r.get('thread_date'), r.get('author'), '|', b)
show('maggard')
show('beige')
