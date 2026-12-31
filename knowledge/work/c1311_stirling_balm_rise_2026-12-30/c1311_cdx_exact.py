import json, urllib.request, subprocess
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
QUERIES = {
 'stirling_balm_collection': 'https://web.archive.org/cdx/search/cdx?url=https://www.stirlingsoap.com/collections/post-shave-balm&output=json&filter=statuscode:200&from=20260901&to=20261230',
 'stirling_balm_collection_all': 'https://web.archive.org/cdx/search/cdx?url=https://www.stirlingsoap.com/collections/post-shave-balm&output=json&filter=statuscode:200',
 'maggard_stirling_prefix': 'https://web.archive.org/cdx/search/cdx?url=maggardrazors.com/products/stirling-soap*&output=json&filter=statuscode:200&from=20260901&to=20261230&collapse=urlkey&limit=200',
}
for name, cdx in QUERIES.items():
    out = f'cdx_{name}.json'
    ok = False
    try:
        req = urllib.request.Request(cdx, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=90) as r:
            data = r.read()
        open(out,'wb').write(data)
        d = json.loads(data)
        rows = d[1:] if d and isinstance(d,list) and d and isinstance(d[0], list) and d[0] and d[0][0] in ('timestamp','urlkey') else d
        print(name, 'OK urllib', len(rows), 'rows')
        for row in rows[:40]:
            print('   ', row)
        ok = True
    except Exception as e:
        print(name, 'urllib FAIL', repr(e)[:200])
    if not ok:
        r = subprocess.run(['curl','-sS','--compressed','-A',UA,'-o',out,'-w','%{http_code} %{size_download}',cdx],
                           capture_output=True, text=True, timeout=90)
        try:
            d = json.load(open(out))
            rows = d[1:] if d and isinstance(d,list) and d and isinstance(d[0], list) and d[0] and d[0][0] in ('timestamp','urlkey') else d
            print(name, 'OK curl', r.stdout.strip(), len(rows), 'rows')
            for row in rows[:40]:
                print('   ', row)
        except Exception as e:
            print(name, 'curl FAIL', r.stdout.strip(), repr(e)[:200], (r.stderr or '')[:200])
