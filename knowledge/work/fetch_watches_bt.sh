#!/bin/bash
# Watch recheck fetch, suffix bt, 2026-11-18 ~01:06 run.
D=~/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
fetch() { # url outfile
  curl -s -A "$UA" -w "HTTP %{http_code} %{size_download}B\n" "$1" -o "$2"
  sleep 15
}
cd "$D" || exit 1
echo "== B&M =="; fetch "https://barristerandmann.com/products.json?limit=250" "barristerandmann_products_2026-11-19bt.json"
echo "== CL =="; fetch "https://chatillonlux.com/products.json?limit=250" "chatillonlux_products_2026-11-19bt.json"
echo "== BlackShip =="; fetch "https://blackshipgroomingco.com/products.json?limit=250" "blackshipgroomingco_products_2026-11-19bt.json"
echo "== BattleBros =="; fetch "https://battlebrothers.com/products.json?limit=250" "battlebrothers_products_2026-11-19bt.json"
echo "== HoM =="; fetch "https://houseofmammoth.com/products.json?limit=250" "houseofmammoth_products_2026-11-19bt.json"
echo "== NA =="
for p in 1 2 3 4 5 6 7; do fetch "https://www.nakedarmor.com/products.json?limit=250&page=$p" "nakedarmor_products_2026-11-19bt_p$p.json"; done
echo "== Maggard =="
for p in $(seq 1 14); do fetch "https://maggardrazors.com/products.json?limit=250&page=$p" "maggardrazors_products_2026-11-19bt_p$p.json"; done
echo DONE
ls -la *br* | awk '{print $5, $9}'
