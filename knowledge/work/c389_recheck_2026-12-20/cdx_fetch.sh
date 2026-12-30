#!/bin/bash
# (389) Stirling balm/oil CDX recheck — run 2026-12-20 ~02:06 EST
# Exact-handle queries; CDX from/to do NOT filter in this sandbox, so fetch all-time and inspect timestamps.
cd ~/workspace/sotd/knowledge/work/c389_recheck_2026-12-20/cdx
for h in executive-man-beard-pre-shave-oil executive-man-post-shave-balm sandalwood-beard-pre-shave-oil sandalwood-post-shave-balm; do
  for attempt in 1 2 3; do
    code=$(curl -s -o "${h}.json" -w "%{http_code}" --max-time 60 "https://web.archive.org/cdx/search/cdx?url=stirlingsoap.com/products/${h}&output=json&collapse=digest")
    if [ "$code" = "200" ] && [ -s "${h}.json" ]; then echo "$h attempt $attempt: HTTP $code, $(wc -c < ${h}.json) bytes"; break; fi
    echo "$h attempt $attempt: HTTP $code (retrying)"; sleep 5
  done
done
ls -la
