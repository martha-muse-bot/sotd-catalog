"""(1130) Raptor price timeline extraction.
Reads the Wayback Etsy shop snapshots (exact CDX original URLs, id_ suffix,
gunzip where needed) and prints the Raptor + HMR listing title/price from the
JSON-LD Product blocks. Method note: the regex must allow '}' between name
and price (the brand object closes) -- use .{0,400}? not [^}]. And never match
on the exact title string: the listing was retitled between Jul and Sep 2025.
"""
import gzip, re, sys

FILES = {
    '20250112': '/home/hatch/workspace/sotd/knowledge/work/c1124_raptor_launch_2026-12-25/rdc_shop_20250112_sdt.html',
    '20250515': 'rdc_shop_20250515183120.html',
    '20250523': 'rdc_shop_20250523124727.html',
    '20250714': 'rdc_shop_20250714.html',
    '20250916': 'rdc_shop_20250916043307.html',
    '20251211': '/home/hatch/workspace/sotd/knowledge/work/c1123_manchuridon_loose_2026-12-25/etsy_shop_snapshot_20251211.html',
}

def load(p):
    raw = open(p, 'rb').read()
    if raw[:2] == b'\x1f\x8b':
        raw = gzip.decompress(raw)
    return raw.decode('utf-8', 'ignore')

for k, p in FILES.items():
    t = load(p)
    n = len(re.findall(r'"@type":"Product"', t))
    for label, pat in [
        ('Raptor', r'"name":"([^"]*[Rr]aptor[^"]*)".{0,400}?"price":"([0-9.]+)"'),
        ('HMR', r'"name":"([^"]*[Hh]igh Mountain Rex[^"]*)".{0,400}?"price":"([0-9.]+)"'),
    ]:
        m = re.search(pat, t)
        print(k, label, m.groups() if m else 'NOT IN ITEMLIST', '| ItemList products:', n)
    months = {'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
              'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}
    dates = sorted(set(re.findall(r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{1,2}, 2025', t)),
                   key=lambda s: (months[s[:3]], int(s[4:].split(',')[0])))
    print('   latest review-ish date in file:', dates[-1] if dates else 'none')
