import json, glob, re
rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    rows.extend(json.load(open(f)))
exp = [r for r in rows if r.get('author') == 'expoqeteer']
for kw in ["Red's", "Reds", "company", "brand", "Etsy", "MakerWorld", "Printables", "sell", "shop", "store", "design"]:
    hits = [r for r in exp if kw.lower() in (r.get('notes') or '').lower()]
    print(f"=== expoqeteer notes '{kw}': {len(hits)} ===")
    for r in hits[:5]:
        n = (r.get('notes') or '')
        i = n.lower().find(kw.lower())
        print(' ', r.get('thread_date'), '| ...', n[max(0,i-80):i+160].replace('\n',' '))
# other authors mentioning expoqeteer / traveler / red in notes
others = [r for r in rows if r.get('author') != 'expoqeteer' and ('expoqeteer' in (r.get('notes') or '').lower() or 'traveler' in (r.get('notes') or '').lower() and 'trotter' not in (r.get('notes') or '').lower())]
print("\n=== other authors mentioning expoqeteer or traveler-in-notes:", len(others), "===")
for r in others[:15]:
    print(' ', r.get('thread_date'), r.get('author'), '|', (r.get('notes') or '')[:200].replace('\n',' '))
# expoqeteer Oct 2026 rows (EoLG series) - list dates/brushes
oct26 = [r for r in exp if (r.get('thread_date') or '').startswith('2026-10')]
print("\n=== expoqeteer Oct 2026 rows:", len(oct26), "===")
for r in sorted(oct26, key=lambda x: x.get('thread_date','')):
    print(' ', r.get('thread_date'), '| brush:', (r.get('brush') or '')[:90])
