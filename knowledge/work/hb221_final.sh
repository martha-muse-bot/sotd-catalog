#!/bin/bash
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
fetch() { curl -s -A "$UA" -w "HTTP %{http_code} %{size_download}B $3\n" "https://web.archive.org/web/${1}id_/https://barristerandmann.com/products/$2" -o "$3"; sleep 30; }
fetch 20240913123510 hand-body-soap-barristers-reserve-waves hb221_waves_20240913.html
fetch 20220702175550 hand-body-soap-barristers-reserve-waves hb221_waves_20220702.html
fetch 20220702181823 hand-body-soap-the-full-measure-of-man hb221_fmm_20220702.html
fetch 20240526093909 hand-body-soap-the-full-measure-of-man hb221_fmm_20240526.html
fetch 20240624235222 hand-body-soap-barristers-reserve-spice hb221_spice_20240624.html
fetch 20240624231138 hand-body-soap-muire-wood hb221_muire_20240624.html
fetch 20241210094947 hand-body-soap-cheshire hb221_cheshire_20241210.html
fetch 20250709124600 hand-body-soap-fougere-gothique hb221_fg_20250709.html
echo FINAL-DONE
