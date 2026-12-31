import json, urllib.request, subprocess, time
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
QUERIES = {
 'oil_window': 'https://web.archive.org/cdx/search/cdx?url=https://www.stirlingsoap.com/products/executive-man-beard-pre-shave-oil&output=json&filter=statuscode:200&from=20260708&to=20261230',
 'products_prefix_window': 'https://web.archive.org/cdx/search/cdx?url=stirlingsoap.com/products/*&output=json&filter=statuscode:200&from=20260708&to=20261230&collapse=urlkey',
}
for name, cdx in QUERIES.items():
    out = f'cdx_{name}.json'
    done = False
    for attempt in range(3):
        try:
            req = urllib.request.Request(cdx, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            open(out,'wb').write(data)
            d = json.loads(data)
            rows = d[1:] if d and isinstance(d[0], list) and d[0] and d[0][0] in ('timestamp','urlkey') else d
            print(name, 'OK urllib attempt', attempt+1, len(rows), 'rows',
                  'first:', rows[0] if rows else None,
                  'last:', rows[-1] if rows else None)
            done = True
            break
        except Exception as e:
            print(name, 'urllib FAIL attempt', attempt+1, repr(e)[:150])
            time.sleep(10)
    if not done:
        print(name, 'ALL URllib ATTEMPTS FAILED — no negative recorded')
