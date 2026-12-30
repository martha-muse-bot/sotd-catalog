#!/bin/bash
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
get() { # ts slug outfile
  curl -s -A "$UA" --compressed "https://web.archive.org/web/${1}id_/https://barristerandmann.com/products/hand-body-soap-${2}" -o "$3"
  echo "$3 $(stat -c%s "$3") bytes"
  sleep 45
}
get 20220525025523 cheshire hb221_cheshire_20220525.html
get 20220927152128 muire-wood hb221_muire_20220927.html
get 20210304033921 barristers-reserve-waves hb221_waves_20210304.html
get 20210304035953 the-full-measure-of-man hb221_fmm_20210304.html
get 20250709124600 fougere-gothique hb221_fg_20250709.html
echo DONE
