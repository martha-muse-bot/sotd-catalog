#!/bin/bash
# (c4-narrow-380) BigCommerce death date: last Wayback capture of stirlingsoap.com
# flat /<slug>/ URLs. Control = known Shopify handle (ben-franklin-witch-hazel-aloe,
# 3 captures 2024-2025 per the (360) run) to prove endpoint health.
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
q() { # name url
  local name="$1" url="$2"
  code=$(curl -s -A "$UA" -w "%{http_code}" --max-time 120 "$url" -o "$name.json")
  echo "$name: HTTP $code $(wc -c < "$name.json" 2>/dev/null) bytes"
  sleep 20
}
# 1. Control: Shopify handle, all captures
q control_benfranklin "http://web.archive.org/cdx/search/cdx?url=stirlingsoap.com/products/ben-franklin-witch-hazel-aloe&output=json&filter=statuscode:200"
# 2. Flat-URL domain sweep, 2017-2019 window: single-segment paths only.
#    urlkey SURT for flat URLs is com,stirlingsoap)/<slug> (no second slash).
q flat_2017_2019 "http://web.archive.org/cdx/search/cdx?url=stirlingsoap.com/*&matchType=domain&output=json&filter=statuscode:200&filter=urlkey:com,stirlingsoap\)/[^/]+%24&from=2017&to=2019&limit=20000"
# 3. Category pages (BigCommerce category URLs are also flat): all captures
q cat_shavesoap "http://web.archive.org/cdx/search/cdx?url=stirlingsoap.com/shave-soap/&output=json&filter=statuscode:200"
q cat_aftershave "http://web.archive.org/cdx/search/cdx?url=stirlingsoap.com/aftershave-splash/&output=json&filter=statuscode:200"
q cat_bathsoap "http://web.archive.org/cdx/search/cdx?url=stirlingsoap.com/bath-soap/&output=json&filter=statuscode:200"
echo DONE
