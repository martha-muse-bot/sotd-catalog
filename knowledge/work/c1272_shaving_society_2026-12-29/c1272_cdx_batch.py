#!/usr/bin/env python3
"""Run 2026-12-29 ~23:06 — CDX batch:
(1271) re-probe warhammer-iceberg / warhammer-universe product URLs (IA was down 21:06);
(1270) any 'shaving-society' Oumo product URL ever captured;
(389) Stirling Executive Man balm/oil Jul 8 -> Dec 29, 2026 window recheck (controls all-time)."""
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

rows = cdx({'url': 'oumoshavingbrush.com/products/*',
            'output': 'json', 'fl': 'timestamp,original,statuscode', 'filter': 'original:.*warhammer-(iceberg|universe).*',
            'collapse': 'urlkey'},
           'cdx_oumo_warhammer_iceberg_universe.json')
if rows:
    for r in rows:
        print('  iceberg/universe:', r)

rows = cdx({'url': 'oumoshavingbrush.com/products/*',
            'output': 'json', 'fl': 'timestamp,original,statuscode', 'filter': 'original:.*shaving-society.*',
            'collapse': 'urlkey'},
           'cdx_oumo_shaving_society.json')
if rows:
    for r in rows:
        print('  society URL:', r)
else:
    print('  (no shaving-society Oumo URL captured — or query failed)')

# (389) controls + window
for name, url, frm, to in [
    ('cdx_389_balm_alltime', 'stirlingsoap.com/products/executive-man-post-shave-balm*', None, None),
    ('cdx_389_oil_alltime', 'stirlingsoap.com/products/executive-man-beard-pre-shave-oil*', None, None),
]:
    rows = cdx({'url': url, 'output': 'json', 'fl': 'timestamp,original,statuscode', 'collapse': 'digest'},
               f'{name}.json')
    if rows:
        print(f'  {name}: latest {rows[-1][0]}; count {len(rows)}')
