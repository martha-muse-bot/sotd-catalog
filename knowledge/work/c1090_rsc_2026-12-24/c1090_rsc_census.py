import json, glob, re, collections

rows = []
for f in sorted(glob.glob('/home/hatch/workspace/sotd/sotd_20*_full.json')):
    with open(f) as fh:
        data = json.load(fh)
    rows.extend(data)
print("total rows:", len(rows))
print("max date:", max(r.get('thread_date','') for r in rows))

# brush-field rows containing RSC (case-insensitive, token-ish)
def has_rsc(s):
    return bool(s) and re.search(r'\bRSC\b', s, re.I)

brush_rows = [r for r in rows if has_rsc(r.get('brush',''))]
print("\nbrush-field RSC rows:", len(brush_rows))
by_author = collections.Counter(r.get('author','') for r in brush_rows)
print("authors:", dict(by_author))
for r in sorted(brush_rows, key=lambda x: x.get('thread_date','')):
    print(r.get('thread_date'), r.get('author'), '|', r.get('brush'), '| notes:', (r.get('notes') or '')[:120])

# expoqeteer full history
exp = [r for r in rows if r.get('author') == 'expoqeteer']
print("\nexpoqeteer total rows:", len(exp))
print("expoqeteer date range:", min(r.get('thread_date','') for r in exp), '->', max(r.get('thread_date','') for r in exp))
rsc_exp = [r for r in exp if any(has_rsc(r.get(k,'')) for k in ('brush','razor','soap','aftershave','fragrance','notes'))]
print("expoqeteer rows mentioning RSC anywhere:", len(rsc_exp))
for r in sorted(rsc_exp, key=lambda x: x.get('thread_date','')):
    print(r.get('thread_date'), '| brush:', r.get('brush'), '| razor:', r.get('razor'), '| notes:', (r.get('notes') or '')[:200])
