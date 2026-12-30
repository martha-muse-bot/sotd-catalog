#!/bin/bash
# Run 2026-12-18 ~05:06 CST — (888) batch-guard flags + standing watches
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
cd ~/workspace/sotd/knowledge/work
curl -s -A "$UA" "https://barristerandmann.com/products.json?limit=250" -o bm_products_2026-12-18_05.json
curl -s -A "$UA" "https://chatillonlux.com/products.json?limit=250" -o cl_products_2026-12-18_05.json
for p in 1 2 3 4; do
  curl -s -A "$UA" "https://stirlingsoap.com/products.json?limit=250&page=$p" -o st${p}_products_2026-12-18_05.json
done
curl -s -A "$UA" -L "https://stirlingsoap.com/pages/scent-descriptions" -o c888_scent_descriptions_2026-12-18.html
echo "sizes:"; wc -c bm_products_2026-12-18_05.json cl_products_2026-12-18_05.json st?_products_2026-12-18_05.json c888_scent_descriptions_2026-12-18.html
echo "counts:"; python3 -c "
import json
for f in ['bm_products_2026-12-18_05.json','cl_products_2026-12-18_05.json','st1_products_2026-12-18_05.json','st2_products_2026-12-18_05.json','st3_products_2026-12-18_05.json','st4_products_2026-12-18_05.json']:
    try:
        d=json.load(open(f)); print(f, len(d.get('products',[])))
    except Exception as e: print(f,'ERR',e)
"
