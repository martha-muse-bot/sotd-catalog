"""(1204) Wayback CDX delist-date brackets for the 2025-2026 delisted Stirling
post-shave-balm scents: Seine Reserve, Praia, Cypress, Outdoor Man, Scarn.
Per scent: (a) prefix query discovers exact product handles + first capture
each; (b) alltime query per balm handle gives first/last 200 capture.
Also a store-wide prefix window query (2026) to show the store WAS crawled
after the last balm captures (genuine absence, not crawl gap).
urllib first (CDX 000s via curl from this sandbox; c389b established urllib works).
"""
import json, urllib.request, urllib.parse, time

UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
BASE = 'https://web.archive.org/cdx/search/cdx'
SCENTS = ['seine-reserve', 'praia', 'cypress', 'outdoor-man', 'scarn']

def cdx(params, outname, retries=3):
    q = urllib.parse.urlencode(params)
    url = f'{BASE}?{q}'
    for attempt in (1, 2, 3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            open(outname, 'wb').write(data)
            try:
                d = json.loads(data)
            except Exception:
                print(outname, 'non-json,', len(data), 'bytes'); return None
            rows = d[1:] if d and isinstance(d[0], list) and d[0] and d[0][0] == 'timestamp' else d
            print(f'{outname}: OK {len(rows)} rows')
            return rows
        except Exception as e:
            print(outname, 'attempt', attempt, 'FAIL', repr(e)[:160])
            time.sleep(5)
    print(outname, 'FAILED all attempts')
    return None

# (a) prefix discovery per scent
for s in SCENTS:
    rows = cdx({'url': f'stirlingsoap.com/products/{s}*', 'output': 'json',
                'fl': 'timestamp,original,statuscode', 'filter': 'statuscode:200',
                'collapse': 'urlkey'},
               f'cdx_{s}_prefix.json')
    if rows:
        for r in rows:
            print('  ', r[0], r[1])

# (b) store-wide 2026 window (collapse=urlkey) — crawl recency proof
rows = cdx({'url': 'stirlingsoap.com/products/*', 'output': 'json',
            'fl': 'timestamp,original,statuscode', 'filter': 'statuscode:200',
            'from': '20260101', 'to': '20261228', 'collapse': 'urlkey'},
           'cdx_products_prefix_2026.json')
if rows:
    print('  store-wide 2026 distinct URLs captured:', len(rows))
    ts = sorted(r[0] for r in rows)
    print('  earliest:', ts[0], 'latest:', ts[-1])
