#!/usr/bin/env python3
"""c1386 fetch script — (1383) Ice flowers: CDX lists + live ARNO page fetches
+ Wayback replay of the Forbidden City product page + CDN image downloads.
Run 2027-01-01 ~17:06 CST. Re-run: python3 c1386_fetch.py (writes .txt log)."""
import urllib.request, urllib.parse, json, socket, time, sys

socket.setdefaulttimeout(30)
LOG = open('c1386_fetch.txt', 'w')
def log(*a):
    print(*a); print(*a, file=LOG); LOG.flush()

UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}

def fetch(url, fn=None):
    for attempt in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA))
            b = r.read()
            if fn:
                open(fn, 'wb').write(b)
            log(url, r.status, len(b))
            return b
        except Exception as e:
            log(url, 'attempt', attempt, 'ERR', repr(e)[:150])
            time.sleep(8)
    return None

# 1. CDX: titanium collection captures 2022-2025
q = ('https://web.archive.org/cdx/search/cdx?url='
     'arnoshavingbrush.com%2Fcollections%2Ftitanium-shaving-brush'
     '&output=json&from=2022&to=2025&filter=statuscode:200&collapse=digest')
rows = json.loads(fetch(q))
log('collection captures:', len(rows) - 1)
for r in rows[1:]:
    log('  ', r[1], r[0])

# 2. CDX: plain-handle product pages
for slug in ['titanium-forbidden-city-shaving-brush-handle',
             'titanium-min-guo-shaving-brush-handle', 'titanium-tomahawk']:
    q = ('https://web.archive.org/cdx/search/cdx?url='
         + urllib.parse.quote('arnoshavingbrush.com/products/' + slug, safe='')
         + '&output=json&filter=statuscode:200')
    rows = json.loads(fetch(q))
    log(slug, 'captures:', len(rows) - 1)
    for r in rows[1:]:
        log('   ', r[1])

# 3. Live ARNO pages
fetch('https://arnoshavingbrush.com/pages/titanium-handle-shape', 'titan_page.html')
fetch('https://arnoshavingbrush.com/blogs/%E6%96%B0%E9%97%BB/titan-tianzun-%E6%B3%B0%E5%9D%A6%E5%A4%A9%E5%B0%8A-studio-introduce',
      'titan_blog.html')

# 4. Wayback replay: Forbidden City product page, capture 2024-10-16 07:50:14
fetch('https://web.archive.org/web/20241016075014id_/https://arnoshavingbrush.com/products/titanium-forbidden-city-shaving-brush-handle',
      'fc_product_20241016.html')

# 5. CDN gallery images (live)
for fn, url in [
    ('DSC1215_ice_flowers.jpg', 'https://arnoshavingbrush.com/cdn/shop/files/DSC1215.jpg?v=1683603370&width=1946'),
    ('DSC3281_polishing.jpg', 'https://arnoshavingbrush.com/cdn/shop/files/DSC3281.jpg?v=1683603370&width=1946'),
    ('DSC3282.jpg', 'https://arnoshavingbrush.com/cdn/shop/files/DSC3282.jpg?v=1683603370&width=1946'),
    ('DSC3283.jpg', 'https://arnoshavingbrush.com/cdn/shop/files/DSC3283.jpg?v=1683603370&width=1946'),
]:
    fetch(url, fn)

# 6. titan.vip retry (expected to fail from sandbox)
for url in ['https://titan.vip/', 'https://titan.vip/products.json?limit=250']:
    fetch(url)

log('done')
