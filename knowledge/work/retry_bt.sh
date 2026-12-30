#!/bin/bash
D=~/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
fetch() { curl -s -A "$UA" -w "HTTP %{http_code} %{size_download}B $2\n" "$1" -o "$2"; sleep 45; }
cd "$D" || exit 1
fetch "https://barristerandmann.com/products.json?limit=250" "barristerandmann_products_2026-11-19bt.json"
fetch "https://blackshipgroomingco.com/products.json?limit=250" "blackshipgroomingco_products_2026-11-19bt.json"
fetch "https://battlebrothers.com/products.json?limit=250" "battlebrothers_products_2026-11-19bt.json"
fetch "https://houseofmammoth.com/products.json?limit=250" "houseofmammoth_products_2026-11-19bt.json"
fetch "https://maggardrazors.com/products.json?limit=250&page=1" "maggardrazors_products_2026-11-19bt_p1.json"
echo RETRY-DONE
