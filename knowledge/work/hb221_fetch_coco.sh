#!/bin/bash
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
get() {
  curl -s -A "$UA" --compressed "https://web.archive.org/web/${1}id_/https://barristerandmann.com/products/hand-body-soap-${2}" -o "$3" -w "$3 %{http_code} %{size_download}B\n"
  sleep 45
}
get 20240913123510 barristers-reserve-waves hb221_waves_20240913.html
get 20241202173632 barristers-reserve-waves hb221_waves_20241202.html
get 20240913125102 the-full-measure-of-man hb221_fmm_20240913.html
get 20241103104841 the-full-measure-of-man hb221_fmm_20241103.html
echo DONE
