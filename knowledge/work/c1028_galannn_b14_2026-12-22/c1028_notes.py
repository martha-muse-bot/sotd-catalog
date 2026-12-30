import json, glob, re
want = ['2021-11-06','2021-11-08','2021-11-10','2021-11-12','2022-01-06','2022-02-13','2022-03-01']
for f in sorted(glob.glob('sotd_*_full.json')):
    with open(f) as fh:
        data = json.load(fh)
    entries = data if isinstance(data, list) else data.get('entries', data.get('posts', []))
    for e in entries:
        if (e.get('author') or '') != 'galannn':
            continue
        d = e.get('thread_date') or ''
        if d in want and re.search(r'b14', (e.get('brush') or ''), re.I):
            print(f"===== {d} brush={e.get('brush')!r}")
            print(f"  soap={e.get('soap')!r}")
            print(f"  aftershave={e.get('aftershave')!r}")
            print(f"  razor={e.get('razor')!r}")
            print(f"  notes={(e.get('notes') or '')[:600]!r}")
