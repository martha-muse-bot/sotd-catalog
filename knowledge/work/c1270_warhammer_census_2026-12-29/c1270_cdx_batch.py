#!/usr/bin/env python3
"""Run 2026-12-29 ~21:06 — CDX batch for (1269) Warhammer census:
did 'warhammer-iceberg' or 'warhammer-universe' listings ever exist?
Also re-probe (389) per its last state (see c1266_cdx_389.txt for query)."""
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
            rows = d[1:] if d and isinstance(d, list) and d and isinstance(d[0], list) and d[0] and d[0][0] == 'timestamp' else d
            print(f'{outname}: OK {len(rows)} rows')
            return rows
        except Exception as e:
            print(outname, 'attempt', attempt, 'FAIL', repr(e)[:140])
            time.sleep(8)
    print(outname, 'FAILED all attempts')
    return None

# (1269) any warhammer-iceberg / warhammer-universe product URLs?
rows = cdx({'url': 'oumoshavingbrush.com/products/*',
            'output': 'json', 'fl': 'timestamp,original,statuscode', 'filter': 'original:.*warhammer-(iceberg|universe).*',
            'collapse': 'urlkey'},
           'cdx_oumo_warhammer_iceberg_universe.json')
if rows:
    for r in rows:
        print('  iceberg/universe:', r)
else:
    print('  (no iceberg/universe warhammer URLs captured — or query failed)')
