#!/usr/bin/env python3
"""Run 2026-12-29 ~13:06 — CDX batch for three open leads:
(1226) Leviathan EdT 30->50 ml flip bracket (any captures after 2025-03-22?);
(1230) retired Oumo Sparrow HANDLE listing (any sparrow URL beyond the knot?);
(1232) Oumo 'Passion' Warhammer 2022 listing (any passion/warhammer URL?)."""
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

# (1226) Leviathan EdT all-time
rows = cdx({'url': 'barristerandmann.com/products/leviathan-eau-de-toilette-30-ml',
            'output': 'json', 'fl': 'timestamp,original,statuscode,digest', 'collapse': 'digest'},
           'cdx_leviathan_edt_alltime.json')
if rows:
    ts200 = sorted(r[0] for r in rows if r[2] == '200')
    print('  Leviathan 200-captures:', len(ts200), 'first:', ts200[0] if ts200 else None, 'last:', ts200[-1] if ts200 else None)
    for ts in ts200:
        print('   ', ts)

# (1230) Oumo sparrow URLs
rows = cdx({'url': 'oumoshavingbrush.com/products/*',
            'output': 'json', 'fl': 'timestamp,original,statuscode', 'filter': 'original:.*sparrow.*',
            'collapse': 'urlkey'},
           'cdx_oumo_sparrow.json')
if rows:
    for r in rows:
        print('  sparrow:', r)

# (1232) Oumo passion / warhammer URLs
rows = cdx({'url': 'oumoshavingbrush.com/products/*',
            'output': 'json', 'fl': 'timestamp,original,statuscode', 'filter': 'original:.*(passion|warhammer).*',
            'collapse': 'urlkey'},
           'cdx_oumo_passion_warhammer.json')
if rows:
    for r in rows:
        print('  passion/warhammer:', r)
