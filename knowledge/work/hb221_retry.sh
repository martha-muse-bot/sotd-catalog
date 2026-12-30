#!/bin/bash
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
fetch() { curl -s -A "$UA" -w "HTTP %{http_code} %{size_download}B $3\n" "https://web.archive.org/web/${1}id_/https://barristerandmann.com/products/$2" -o "$3"; sleep 30; }
fetch 20250709124600 hand-body-soap-fougere-gothique hb221_fg_20250709.html
fetch 20240913123510 hand-body-soap-barristers-reserve-waves hb221_waves_20240913.html
fetch 20241202173632 hand-body-soap-barristers-reserve-waves hb221_waves_20241202.html
fetch 20230402093006 hand-body-soap-barristers-reserve-spice hb221_spice_20230402.html
fetch 20241103200101 hand-body-soap-barristers-reserve-spice hb221_spice_20241103.html
fetch 20210805233306 hand-body-soap-barristers-reserve-waves hb221_waves_20210805.html
fetch 20211019123614 hand-body-soap-barristers-reserve-waves hb221_waves_20211019.html
fetch 20210508020939 hand-body-soap-the-full-measure-of-man hb221_fmm_20210508.html
fetch 20211019125957 hand-body-soap-the-full-measure-of-man hb221_fmm_20211019.html
echo RETRY-DONE
