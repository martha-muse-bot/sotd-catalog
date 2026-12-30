import glob, re, json
files = sorted(glob.glob('c841_sitemap_20*.xml'))
tests = {
 'barbershop-soap': r'barbershop-shave-soap',
 'd-503-soap': r'd-503-shave-soap',
 'sb-129-soap': r'sb-129-shave-soap',
 'sb-129-splash': r'sb-129-aftershave-splash',
 'christmas-eve-soap': r'christmas-eve-shave-soap',
 'autumn-glory-soap': r'autumn-glory-shave-soap',
 'pumpkin-spice-soap': r'pumpkin-spice-shave-soap',
 'eggnog-soap': r'eggnog-shave-soap',
 'eggnog-splash': r'eggnog-aftershave-splash',
 'candy-cane-soap': r'candy-cane-shave-soap',
 'gingerbread-man-soap': r'gingerbread-man-shave-soap',
 'chestnuts-roasting-soap': r'chestnuts-roasting-shave-soap',
 'northumbria-soap': r'northumbria-shave-soap',
 'lampasas-soap': r'lampasas-shave-soap',
 'northumbria-edt': r'northumbria-eau-de-toilette',
 'lampasas-splash': r'lampasas-aftershave-splash',
 'ski-lodge-soap': r'ski-lodge-shave-soap',
 'apple-waffle-soap': r'apple-waffle-shave-soap',
 'bonafide-soap': r'bonafide-shave-soap',
 'hot-apple-cider-soap': r'hot-apple-cider-shave-soap',
 'deton-8-soap': r'deton-8-shave-soap',
}
out = {}
for f in files:
    txt = open(f, encoding='utf-8', errors='replace').read()
    locs = txt.count('<loc>')
    out[f] = {'locs': locs, 'real': locs > 100}
    for label, pat in tests.items():
        out[f][label] = bool(re.search(pat, txt)) if locs > 100 else None
json.dump(out, open('c848_matrix_2026-12-17.json','w'), indent=1)
# print per-scent timelines
dates = [f.replace('c841_sitemap_','').replace('.xml','') for f in files]
for label in tests:
    cells = []
    for f in files:
        v = out[f][label]
        cells.append('?' if v is None else ('Y' if v else '.'))
    print(f"{label:26s} {''.join(cells)}")
print()
print('dates order:', ' '.join(dates))
