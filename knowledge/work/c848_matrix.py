import glob, re, os
files = sorted(glob.glob('c841_sitemap_20*.xml'))
# stems to test: (label, regex on handle text)
tests = {
 'barbershop-soap (CTRL)': r'barbershop-shave-soap',
 'd-503-soap (CTRL seasonal)': r'd-503-shave-soap',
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
print('file'.ljust(28), 'locs', ' '.join(tests.keys()))
for f in files:
    txt = open(f, encoding='utf-8', errors='replace').read()
    locs = txt.count('<loc>')
    row = []
    for label, pat in tests.items():
        row.append('Y' if re.search(pat, txt) else ('.' if locs > 100 else '?'))
    print(f.ljust(28), str(locs).ljust(5), ' '.join(row))
print()
print('legend: Y=present .=absent ?=file not a real sitemap (too few locs)')
