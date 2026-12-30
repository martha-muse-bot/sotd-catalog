#!/bin/bash
# Run 2026-12-20 ~12:06 EST — (955) Maggard BF2026 pickup watch + (961) gatsby.sg recheck + standing watches
cd ~/workspace/sotd/knowledge/work/c963_maggard_bf2026_2026-12-20/watches
UA_BROWSER="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
fetch() { # url outfile [ua]
  local ua="${3:-}"
  for a in 1 2 3; do
    if [ -n "$ua" ]; then code=$(curl -s -A "$ua" -o "$2" -w "%{http_code}" --max-time 60 -L "$1"); else code=$(curl -s -o "$2" -w "%{http_code}" --max-time 60 -L "$1"); fi
    if [ "$code" = "200" ] && [ -s "$2" ]; then echo "$2: HTTP $code $(wc -c < $2) bytes"; return 0; fi
    echo "$2 attempt $a: HTTP $code"; sleep 5
  done
  echo "$2: FAILED after 3 attempts"
}
# Shopify feeds — default UA (Chrome UA trips Shopify WAF per c389 note)
fetch "https://barristerandmann.com/products.json?limit=250" bm_products_2026-12-20_12.json
fetch "https://chatillonlux.com/products.json?limit=250" cl_products_2026-12-20_12.json
for p in 1 2 3 4; do fetch "https://stirlingsoap.com/products.json?limit=250&page=$p" st_p${p}_products_2026-12-20_12.json; done
fetch "https://www.stirlingsoap.com/pages/scent-descriptions" scent_desc.html "$UA_BROWSER"
# La Barberia canonical pages
fetch "https://www.labarberiashop.com/en/pre-post-shave/1786-tfs-511-aftershave-lotion-100-ml-8004214002722.html" tfs511_as.html "$UA_BROWSER"
fetch "https://www.labarberiashop.com/es/jabones-afeitar/1785-jabon-de-afeitar-tfs-511-150-ml-8004214002715.html" tfs511_soap.html "$UA_BROWSER"
fetch "https://www.labarberiashop.com/en/pre-post-shave/1133-tfs-75-anniversary-aftershave-witch-hazel-oak-100ml-8004214001923.html" tfs75_as.html "$UA_BROWSER"
fetch "https://www.labarberiashop.com/en/home/1132-tfs-75th-anniversary-witch-hazel-oak-shaving-soap-150-mlr-8004214001916.html" tfs75_soap.html "$UA_BROWSER"
# Maggard BF2026 searches (955)
cd ..
for s in liguria peffercorn goron-spice yue rejuvenation senescence verbena mellon brutish; do
  fetch "https://maggardrazors.com/search?q=$s" maggard_${s}.html "$UA_BROWSER"
done
# gatsby.sg shaving page (961)
fetch "https://gatsby.sg/product/facecare/shaving/" gatsby_sg_shaving_2026-12-20.html "$UA_BROWSER"
echo DONE
