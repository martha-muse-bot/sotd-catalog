#!/bin/bash
# Watch recheck fetch, suffix db, 2026-11-21 ~21:06 run — PART 2 (NA + Maggard only).
# Part 1 (B&M, CL, BlackShip, BattleBros, HoM) already fetched to db files.
# NOTE: do NOT generate this script with blind s/da/db/g — "nakedarmor" contains "da".
D=~/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
fetch() { # url outfile
  local url="$1" out="$2" tmp="$out.tmp" attempt code size ok
  for attempt in 1 2 3; do
    rm -f "$tmp"
    code=$(curl -s -A "$UA" -w "%{http_code}" "$url" -o "$tmp")
    size=$(stat -c%s "$tmp" 2>/dev/null || echo 0)
    ok=$(python3 -c "import json,sys; d=json.load(open('$tmp')); sys.exit(0 if 'products' in d else 1)" 2>/dev/null && echo yes || echo no)
    echo "$out attempt $attempt: HTTP $code ${size}B json=$ok"
    if [ "$code" = "200" ] && [ "$ok" = "yes" ]; then
      mv "$tmp" "$out"
      sleep 15
      return 0
    fi
    rm -f "$tmp"
    if [ "$attempt" -lt 3 ]; then
      sleep $((30 * attempt))
    fi
  done
  echo "FAILED: $out after 3 attempts"
  return 1
}
cd "$D" || exit 1
fail=0
echo "== NA =="
for p in 1 2 3 4 5 6 7; do fetch "https://www.nakedarmor.com/products.json?limit=250&page=$p" "nakedarmor_products_2026-11-21db_p$p.json" || fail=1; done
echo "== Maggard =="
for p in $(seq 1 14); do fetch "https://maggardrazors.com/products.json?limit=250&page=$p" "maggardrazors_products_2026-11-21db_p$p.json" || fail=1; done
echo "== VALIDATE =="
python3 - <<'PYEOF'
import json, glob, sys
D = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots"
files = sorted(glob.glob(D + "/*2026-11-21db*.json"))
print("files:", len(files))
bad = []
for f in files:
    try:
        d = json.load(open(f))
        assert "products" in d, "no products key"
    except Exception as e:
        bad.append((f, str(e)))
print("bad:", bad if bad else "none")
sys.exit(1 if bad or len(files) != 26 else 0)
PYEOF
echo "validate exit: $?"
echo DONE
ls -la *2026-11-21db* | awk '{print $5, $9}'
exit $fail
