import glob, re, json
files = sorted(glob.glob('c841_sitemap_20*.xml'))
# stems tested as PREFIXES of product-URL handles (catches -2oz/-3oz/-cologne variants)
tests = {
 'barbershop-soap': 'barbershop-shave-soap',
 'd-503-soap': 'd-503-shave-soap',
 'sb-129-soap': 'sb-129-shave-soap',
 'sb-129-splash': 'sb-129-aftershave-splash',
 'christmas-eve-soap': 'christmas-eve-shave-soap',
 'autumn-glory-soap': 'autumn-glory-shave-soap',
 'autumn-glory-splash': 'autumn-glory-aftershave-splash',
 'pumpkin-spice-soap': 'pumpkin-spice-shave-soap',
 'eggnog-soap': 'eggnog-shave-soap',
 'eggnog-splash': 'eggnog-aftershave-splash',
 'candy-cane-soap': 'candy-cane-shave-soap',
 'candy-cane-splash': 'candy-cane-aftershave-splash',
 'gingerbread-man-soap': 'gingerbread-man-shave-soap',
 'chestnuts-roasting-soap': 'chestnuts-roasting-shave-soap',
 'northumbria-soap': 'northumbria-shave-soap',
 'northumbria-splash': 'northumbria-aftershave-splash',
 'northumbria-edt': 'northumbria-eau-de-toilette',
 'lampasas-soap': 'lampasas-shave-soap',
 'lampasas-splash': 'lampasas-aftershave-splash',
 'ski-lodge-soap': 'ski-lodge-shave-soap',
 'apple-waffle-soap': 'apple-waffle-shave-soap',
 'bonafide-soap': 'bonafide-shave-soap',
 'hot-apple-cider-soap': 'hot-apple-cider-shave-soap',
 'deton-8-soap': 'deton-8-shave-soap',
 'deton8-soap': 'deton8-shave-soap',
}
out = {}
for f in files:
    txt = open(f, encoding='utf-8', errors='replace').read()
    prod_urls = re.findall(r'<loc>https://www\.stirlingsoap\.com/products/([a-z0-9\-\.]+)</loc>', txt)
    locs = txt.count('<loc>')
    out[f] = {'locs': locs, 'real': locs > 100}
    for label, stem in tests.items():
        # prefix match on product-URL handle, exact handle OR handle starting with stem+'-'
        hit = [u for u in prod_urls if u == stem or u.startswith(stem + '-')]
        out[f][label] = hit if locs > 100 else None
json.dump(out, open('c848_matrix4_2026-12-17.json','w'), indent=1)
dates = [f.replace('c841_sitemap_','').replace('.xml','') for f in files]
print('dates:', ' '.join(dates))
for label in tests:
    cells = []
    for f in files:
        v = out[f][label]
        cells.append('?' if v is None else ('Y' if v else '.'))
    print(f"{label:26s} {''.join(cells)}")
print()
# show actual handles found for the tricky ones
for label in ['sb-129-splash','northumbria-soap','northumbria-splash','northumbria-edt','lampasas-soap','lampasas-splash','bonafide-soap','deton-8-soap']:
    print(label, '->', {f.replace('c841_sitemap_','').replace('.xml',''): out[f][label] for f in files if out[f][label]})
