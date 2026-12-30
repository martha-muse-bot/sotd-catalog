#!/bin/bash
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
get() {
  curl -s -A "$UA" --compressed "https://web.archive.org/web/${1}id_/https://barristerandmann.com/products/hand-body-soap-${2}" -o "$3"
  echo "$3 $(stat -c%s "$3") bytes"
  sleep 45
}
get 20210805233306 barristers-reserve-waves hb221_waves_20210805.html
get 20211019123614 barristers-reserve-waves hb221_waves_20211019.html
get 20210508020939 the-full-measure-of-man hb221_fmm_20210508.html
get 20211019125957 the-full-measure-of-man hb221_fmm_20211019.html
echo DONE
