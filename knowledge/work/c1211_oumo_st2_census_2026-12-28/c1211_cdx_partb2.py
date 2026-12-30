#!/usr/bin/env python3
"""(1204) part (b2) — LAST-capture dates (no collapse) for the delisted
Stirling post-shave-balm handles + the two shave-soap handles with Jun 2026
versions. collapse=digest in part (b) gives first-seen per version only;
the delist bracket needs the last 200 capture.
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
            d = json.loads(data)
            rows = d[1:] if d and isinstance(d[0], list) and d[0] and d[0][0] == 'timestamp' else d
            print(f'{outname}: OK {len(rows)} rows')
            return rows
        except Exception as e:
            print(outname, 'attempt', attempt, 'FAIL', repr(e)[:120])
            time.sleep(8)
    print(outname, 'FAILED all attempts')
    return None

HANDLES = ['seine-reserve-post-shave-balm', 'praia-post-shave-balm',
           'cypress-post-shave-balm', 'outdoor-man-post-shave-balm',
           'scarn-post-shave-balm', 'praia-shave-soap', 'outdoor-man-shave-soap',
           'scarn-shave-soap']
for h in HANDLES:
    rows = cdx({'url': f'stirlingsoap.com/products/{h}', 'output': 'json',
                'fl': 'timestamp,original,statuscode', 'limit': '5000'},
               f'cdx_{h}_last.json')
    if rows:
        ts200 = sorted(r[0] for r in rows if r[2] == '200')
        ts404 = sorted(r[0] for r in rows if r[2] == '404')
        print(f'  {h}: n={len(rows)} first200={ts200[0] if ts200 else None} '
              f'last200={ts200[-1] if ts200 else None} n404={len(ts404)} '
              f'first404={ts404[0] if ts404 else None} last404={ts404[-1] if ts404 else None}')
    time.sleep(2)
