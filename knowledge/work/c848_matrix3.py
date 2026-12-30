import glob, re, json
files = sorted(glob.glob('c841_sitemap_20*.xml'))
tests = {
 'barbershop-soap': 'barbershop-shave-soap',
 'd-503-soap': 'd-503-shave-soap',
 'sb-129-soap': 'sb-129-shave-soap',
 'sb-129-splash': 'sb-129-aftershave-splash',
 'christmas-eve-soap': 'christmas-eve-shave-soap',
 'autumn-glory-soap': 'autumn-glory-shave-soap',
 'pumpkin-spice-soap': 'pumpkin-spice-shave-soap',
 'eggnog-soap': 'eggnog-shave-soap',
 'eggnog-splash': 'eggnog-aftershave-splash',
 'candy-cane-soap': 'candy-cane-shave-soap',
 'gingerbread-man-soap': 'gingerbread-man-shave-soap',
 'chestnuts-roasting-soap': 'chestnuts-roasting-shave-soap',
 'northumbria-soap': 'northumbria-shave-soap',
 'lampasas-soap': 'lampasas-shave-soap',
 'northumbria-edt': 'northumbria-eau-de-toilette',
 'lampasas-splash': 'lampasas-aftershave-splash',
 'ski-lodge-soap': 'ski-lodge-shave-soap',
 'apple-waffle-soap': 'apple-waffle-shave-soap',
 'bonafide-soap': 'bonafide-shave-soap',
 'hot-apple-cider-soap': 'hot-apple-cider-shave-soap',
 'deton-8-soap': 'deton-8-shave-soap',
 'deton8-soap': 'deton8-shave-soap',
 'autumn-glory-splash': 'autumn-glory-aftershave-splash',
 'candy-cane-splash': 'candy-cane-aftershave-splash',
}
out = {}
for f in files:
    txt = open(f, encoding='utf-8', errors='replace').read()
    # product URLs only: <loc>https://www.stirlingsoap.com/products/<handle></loc>
    prod_urls = set(re.findall(r'<loc>https://www\.stirlingsoap\.com/products/([a-z0-9\-\.]+)</loc>', txt))
    locs = txt.count('<loc>')
    out[f] = {'locs': locs, 'real': locs > 100, 'prod_urls': len(prod_urls)}
    for label, h in tests.items():
        out[f][label] = (h in prod_urls) if locs > 100 else None
json.dump({k: {kk: vv for kk, vv in v.items() if kk != 'prod_urls'} for k, v in out.items()}, open('c848_matrix3_2026-12-17.json','w'), indent=1)
dates = [f.replace('c841_sitemap_','').replace('.xml','') for f in files]
print('dates:', ' '.join(dates))
for label in tests:
    cells = []
    for f in files:
        v = out[f][label]
        cells.append('?' if v is None else ('Y' if v else '.'))
    print(f"{label:26s} {''.join(cells)}")
print()
print('--- image-filename trap check: handles present ONLY as images (not product URLs) ---')
for f in files:
    txt = open(f, encoding='utf-8', errors='replace').read()
    prod_urls = set(re.findall(r'<loc>https://www\.stirlingsoap\.com/products/([a-z0-9\-\.]+)</loc>', txt))
    for label, h in tests.items():
        if h not in prod_urls and re.search(re.escape(h), txt) and txt.count('<loc>') > 100:
            print(f, label, '-> raw-text hit but NO product URL (image-only?)')
