import json, sys

def load(p):
    with open(p) as f:
        return json.load(f)

# knot.json structure
knot = load('/home/hatch/workspace/sotd/catalog/catalog_merged/knot.json')
entries = knot['entries'] if isinstance(knot, dict) else knot
print('knot entries:', len(entries))
for e in entries:
    print('KNOT', e.get('id'), '|', e.get('status'), '|', e.get('brand'), '|', e.get('product'))

brush = load('/home/hatch/workspace/sotd/catalog/catalog_merged/brush.json')
items = brush['entries'] if isinstance(brush, dict) else brush
print('brush entries:', len(items))
for v in items:
    s = json.dumps(v).lower()
    if 'munchuridon' in s or 'nebuloyalty' in s or 'manchuridon' in s:
        print('BRUSH HIT', v.get('id'), '|', v.get('status'), '|', v.get('brand'), '|', v.get('product'))
        print('  aliases:', v.get('aliases'))
        att = v.get('attestation') or {}
        print('  attestation uses:', att.get('uses'), 'authors:', att.get('distinct_authors'), 'years:', att.get('years'))
        print('  evidence:', [(e.get('type'), e.get('url')) for e in (v.get('evidence') or [])])
        print('  decisions:', v.get('decisions'))
        print('  match_notes:', (v.get('match_notes') or '')[:400])
