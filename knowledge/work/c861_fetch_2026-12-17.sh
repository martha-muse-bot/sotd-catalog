#!/bin/bash
# Fetch live Shopify products.json feeds + Scent Descriptions page (browser UA)
cd /home/hatch/workspace/sotd/knowledge/work
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
curl -s -A "$UA" "https://barristerandmann.com/products.json?limit=250" -o bm_products_2026-12-17_11.json
curl -s -A "$UA" "https://chatillonlux.com/products.json?limit=250" -o cl_products_2026-12-17_11.json
for i in 1 2 3 4; do
  curl -s -A "$UA" "https://stirlingsoap.com/products.json?limit=250&page=$i" -o st${i}_products_2026-12-17_11.json
done
curl -s -A "$UA" "https://stirlingsoap.com/pages/scent-descriptions" -o c861_scent_descriptions_2026-12-17.html
ls -la bm_products_2026-12-17_11.json cl_products_2026-12-17_11.json st*_products_2026-12-17_11.json c861_scent_descriptions_2026-12-17.html
