import json, glob, re, collections
files = sorted(glob.glob('/home/hatch/workspace/sotd/sotd_*_full.json'))
rows = []
for f in files:
    try:
        d = json.load(open(f))
    except Exception as e:
        print("SKIP", f, e); continue
    rows.extend(d)
print("corpus rows:", len(rows))
# field names probe
print("keys sample:", list(rows[0].keys()) if rows else None)
raptor = [r for r in rows if 'raptor' in json.dumps(r).lower()]
print("rows mentioning raptor anywhere:", len(raptor))
# brush-field rows
def brush_text(r):
    return str(r.get('brush','') or '')
br = [r for r in rows if 'raptor' in brush_text(r).lower()]
print("brush-field raptor rows:", len(br))
c = collections.Counter(brush_text(r) for r in br)
for k,v in c.most_common(40):
    print(v, "|", k)
# authors
print("authors:", collections.Counter(r.get('author','?') for r in br).most_common(10))
# notes mentioning raptor with fibre-ish words
fibre_words = ['fibre','fiber','synthetic','g5c','stf','muhle','mühle','yaqi','ap shave','plissoft','cashmere','tuxedo','backbone','splay','soft']
notes = [r for r in raptor if any(w in str(r.get('notes','') or '').lower() for w in fibre_words)]
print("raptor rows with fibre-ish notes:", len(notes))
for r in notes[:40]:
    print(r.get('date'), r.get('author'), "| brush:", brush_text(r)[:110], "| notes:", str(r.get('notes',''))[:300].replace('\n',' '))
