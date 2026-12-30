#!/usr/bin/env python3
"""(1218) Leviathan EdT '30 ml' handle history — CDX capture list for the
EdT product URL, then fetch one old + one new archived snapshot and read the
<title>/product title to see whether it was ever sold as 30 ml.
(1221) B&M homepage captures Dec 26-28, 2026 for the shopifyrate restock-banner claim."""
import json, urllib.request, urllib.parse, time, subprocess, re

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

# (1218) Leviathan EdT captures, all time
rows = cdx({'url': 'barristerandmann.com/products/leviathan-eau-de-toilette-30-ml',
            'output': 'json', 'fl': 'timestamp,original,statuscode,digest', 'collapse': 'digest'},
           'cdx_leviathan_edt_alltime.json')
if rows:
    ts200 = sorted(r[0] for r in rows if r[2] == '200')
    print('  200-captures:', len(ts200), 'first:', ts200[0] if ts200 else None, 'last:', ts200[-1] if ts200 else None)
    for ts in (ts200[:3] + ts200[-3:] if len(ts200) > 6 else ts200):
        print('   ', ts)

# (1221) B&M homepage captures Dec 20-28 2026
rows2 = cdx({'url': 'barristerandmann.com/', 'output': 'json',
             'fl': 'timestamp,original,statuscode', 'from': '20261220', 'to': '20261229'},
            'cdx_bm_home_dec2026.json')
if rows2:
    for r in rows2:
        print('  home:', r)
