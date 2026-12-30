#!/usr/bin/env python3
"""(1204) part (b) — alltime capture history per delisted Stirling
post-shave-balm handle (Seine Reserve, Praia, Cypress, Outdoor Man, Scarn),
plus the shave-soap handle for the line bracket. No statuscode filter, so
404 captures (delist signal) show alongside 200s. CDX was up 2026-12-28
13:0x for prefix queries; Cypress prefix still failed — retried here.
"""
import json, urllib.request, urllib.parse, time

UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
BASE = 'https://web.archive.org/cdx/search/cdx'

def cdx(params, outname, retries=4):
    q = urllib.parse.urlencode(params)
    url = f'{BASE}?{q}'
    for attempt in (1, 2, 3, 4):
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
            print(outname, 'attempt', attempt, 'FAIL', repr(e)[:120])
            time.sleep(8)
    print(outname, 'FAILED all attempts')
    return None

HANDLES = {
    'seine-reserve': ['seine-reserve-post-shave-balm', 'seine-reserve-shave-soap',
                      'seine-reserve-aftershave-splash'],
    'praia': ['praia-post-shave-balm', 'praia-shave-soap', 'praia-aftershave-splash'],
    'cypress': ['cypress-post-shave-balm', 'cypress-shave-soap', 'cypress-aftershave-splash'],
    'outdoor-man': ['outdoor-man-post-shave-balm', 'outdoor-man-shave-soap',
                    'outdoor-man-aftershave-splash'],
    'scarn': ['scarn-post-shave-balm', 'scarn-shave-soap', 'scarn-aftershave-splash'],
}

for scent, handles in HANDLES.items():
    for h in handles:
        rows = cdx({'url': f'stirlingsoap.com/products/{h}', 'output': 'json',
                    'fl': 'timestamp,original,statuscode,digest', 'collapse': 'digest'},
                   f'cdx_{h}_alltime.json')
        if rows:
            ts200 = sorted(r[0] for r in rows if r[2] == '200')
            ts404 = sorted(r[0] for r in rows if r[2] == '404')
            print(f'  {h}: {len(rows)} captures; first200={ts200[0] if ts200 else None} '
                  f'last200={ts200[-1] if ts200 else None}; 404s={len(ts404)}'
                  f' first404={ts404[0] if ts404 else None}')
        time.sleep(2)

# Cypress prefix retry (failed in the first pass)
rows = cdx({'url': 'stirlingsoap.com/products/cypress*', 'output': 'json',
            'fl': 'timestamp,original,statuscode', 'filter': 'statuscode:200',
            'collapse': 'urlkey'}, 'cdx_cypress_prefix.json')
if rows:
    for r in rows:
        print('  ', r[0], r[1])
