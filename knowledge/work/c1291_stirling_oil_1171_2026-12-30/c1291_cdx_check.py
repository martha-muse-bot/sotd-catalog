import json, urllib.request, subprocess
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
QUERIES = {
 'oil_window': 'https://web.archive.org/cdx/search/cdx?url=https://www.stirlingsoap.com/products/executive-man-beard-pre-shave-oil&output=json&filter=statuscode:200&from=20260708&to=20261230',
 'oil_alltime': 'https://web.archive.org/cdx/search/cdx?url=https://www.stirlingsoap.com/products/executive-man-beard-pre-shave-oil&output=json&filter=statuscode:200',
 'balm_window': 'https://web.archive.org/cdx/search/cdx?url=https://www.stirlingsoap.com/products/executive-man-post-shave-balm&output=json&filter=statuscode:200&from=20260708&to=20261230',
 'products_prefix_window': 'https://web.archive.org/cdx/search/cdx?url=stirlingsoap.com/products/*&output=json&filter=statuscode:200&from=20260708&to=20261230&collapse=urlkey',
 'oil_any_window': 'https://web.archive.org/cdx/search/cdx?url=stirlingsoap.com/products/*&output=json&filter=statuscode:200&from=20260708&to=20261230&filter=original:.*oil.*&collapse=urlkey',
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
        rows = d[1:] if d and isinstance(d[0], list) and d[0] and d[0][0] in ('timestamp','urlkey') else d
        print(name, 'OK urllib', len(rows), 'rows',
              'first:', rows[0] if rows else None,
              'last:', rows[-1] if rows else None)
        ok = True
    except Exception as e:
        print(name, 'urllib FAIL', repr(e)[:200])
    if not ok:
        r = subprocess.run(['curl','-sS','--compressed','-A',UA,'-o',out,'-w','%{http_code} %{size_download}',cdx],
                           capture_output=True, text=True, timeout=90)
        try:
            d = json.load(open(out))
            rows = d[1:] if d and isinstance(d[0], list) and d[0] and d[0][0] in ('timestamp','urlkey') else d
            print(name, 'OK curl', r.stdout.strip(), len(rows), 'rows',
                  'first:', rows[0] if rows else None,
                  'last:', rows[-1] if rows else None)
        except Exception as e:
            print(name, 'curl FAIL', r.stdout.strip(), repr(e)[:200], (r.stderr or '')[:200])
