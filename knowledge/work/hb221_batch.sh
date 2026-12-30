#!/bin/bash
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
fetch() { curl -s -A "$UA" -w "HTTP %{http_code} %{size_download}B $3\n" "https://web.archive.org/web/${1}id_/https://barristerandmann.com/products/$2" -o "$3"; sleep 20; }
# retries of 429s (launch windows)
fetch 20210304033921 hand-body-soap-barristers-reserve-waves hb221_waves_20210304.html
fetch 20210304035953 hand-body-soap-the-full-measure-of-man hb221_fmm_20210304.html
fetch 20250709124600 hand-body-soap-fougere-gothique hb221_fg_20250709.html
# pre/post goat->coconut pairs
fetch 20240913123510 hand-body-soap-barristers-reserve-waves hb221_waves_20240913.html
fetch 20241202173632 hand-body-soap-barristers-reserve-waves hb221_waves_20241202.html
fetch 20240913125102 hand-body-soap-the-full-measure-of-man hb221_fmm_20240913.html
fetch 20241103104841 hand-body-soap-the-full-measure-of-man hb221_fmm_20241103.html
fetch 20230402093006 hand-body-soap-barristers-reserve-spice hb221_spice_20230402.html
fetch 20241103200101 hand-body-soap-barristers-reserve-spice hb221_spice_20241103.html
fetch 20250116193014 hand-body-soap-barristers-reserve-spice hb221_spice_20250116.html
fetch 20240913105139 hand-body-soap-cheshire hb221_cheshire_20240913.html
fetch 20250119153656 hand-body-soap-cheshire hb221_cheshire_20250119.html
fetch 20241010075451 hand-body-soap-muire-wood hb221_muire_20241010.html
fetch 20241214014336 hand-body-soap-muire-wood hb221_muire_20241214.html
echo BATCH-DONE
