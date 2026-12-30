import json, urllib.request, urllib.error
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
URLS = {
 'balm': 'https://www.stirlingsoap.com/products/executive-man-post-shave-balm',
 'oil': 'https://www.stirlingsoap.com/products/executive-man-beard-pre-shave-oil',
}
for name, url in URLS.items():
    for label, q in [('window', 'from=20260708&to=20261227'), ('alltime', '')]:
        cdx = f'https://web.archive.org/cdx/search/cdx?url={url}&output=json&filter=statuscode:200&{q}'
        out = f'cdx_{name}_{label}.json'
        try:
            req = urllib.request.Request(cdx, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            open(out,'wb').write(data)
            d = json.loads(data)
            rows = d[1:] if d and d[0][0]=='timestamp' else d
            print(name, label, 'OK', len(rows), 'rows', 'first:', rows[0][0] if rows else None, 'last:', rows[-1][0] if rows else None)
        except Exception as e:
            print(name, label, 'FAIL', repr(e)[:200])
