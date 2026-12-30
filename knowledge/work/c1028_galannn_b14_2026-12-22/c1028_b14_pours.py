import json, glob, re, collections
# all brush rows containing B14 (case-insensitive, word-boundary-ish)
rows = []
for f in sorted(glob.glob('sotd_*_full.json')):
    with open(f) as fh:
        data = json.load(fh)
    entries = data if isinstance(data, list) else data.get('entries', data.get('posts', []))
    for e in entries:
        b = e.get('brush') or ''
        if re.search(r'\bB14\b', b):
            rows.append((e.get('thread_date') or '', e.get('author') or '', b))
print(f"total B14 brush rows: {len(rows)}")
named = collections.Counter()
for d, a, b in rows:
    # strip batch/handle tokens to find pour names
    print(f"{d} u/{a} | {b!r}")
