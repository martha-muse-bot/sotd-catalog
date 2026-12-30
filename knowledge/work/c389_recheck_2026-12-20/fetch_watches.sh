#!/bin/bash
# Standing store watches — run 2026-12-20 ~02:06 EST; default UA (Chrome UA trips Shopify WAF)
cd ~/workspace/sotd/knowledge/work/c389_recheck_2026-12-20/watches
fetch() { # url outfile
  for a in 1 2 3; do
    code=$(curl -s -o "$2" -w "%{http_code}" --max-time 60 "$1")
    if [ "$code" = "200" ] && [ -s "$2" ]; then echo "$2: HTTP $code $(wc -c < $2) bytes"; return 0; fi
    echo "$2 attempt $a: HTTP $code"; sleep 5
  done
  echo "$2: FAILED after 3 attempts"
}
fetch "https://barristermann.com/products.json?limit=250" bm_products_2026-12-20_02.json
fetch "https://chatillonlux.com/products.json?limit=250" cl_products_2026-12-20_02.json
for p in 1 2 3 4; do fetch "https://stirlingsoap.com/products.json?limit=250&page=$p" st_p${p}_products_2026-12-20_02.json; done
python3 -c "
import json,glob
for f in sorted(glob.glob('*.json')):
    try:
        d=json.load(open(f)); print(f, 'valid JSON,', len(d.get('products',[])), 'products')
    except Exception as e:
        print(f, 'INVALID:', e)
"
