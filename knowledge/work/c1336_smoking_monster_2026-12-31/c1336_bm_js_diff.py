import json
OLD = '/home/hatch/workspace/sotd/knowledge/work/c1322_ming_exceed_2026-12-31/c1316_bm_js_resweep.json'
NEW = '/home/hatch/workspace/sotd/knowledge/work/c1336_smoking_monster_2026-12-31/c1336_bm_js_resweep.json'
old = json.load(open(OLD)); new = json.load(open(NEW))
print('old keys:', list(old.keys()))
print('new keys:', list(new.keys()))
print('fails: 16/16 (see c1336_bm_js.txt); no quantity claim this run.')
print('baseline note: c1324 run overwrote its resweep file with {}; last good baseline is c1322 (07:06), Bay Rum -33 only.')
