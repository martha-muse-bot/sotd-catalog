#!/bin/bash
# Watch recheck fetch, suffix fs, 2026-12-02 ~09:06 run.
# WARNING: do NOT regenerate the next suffix by bare sed s/ep/eq/g on the URL line —
# "houseofmammoth" contains "eo" and a bare s/eo/ep/g once rewrote it to "housepfmammoth"
# (HoM 000-failed all 3 attempts this run); use quoted-token replacement instead.
# (c4-narrow-392): NO custom User-Agent — the Chrome UA got 403-walled on every
# Shopify store this run; curl default UA returns 200 everywhere (verified
# 2026-11-25 ~01:30 CST on B&M/CL/NA p6/Maggard p1/CGC).
# Resolves (c4-narrow-268) reuse: retry + backoff on HTTP 429 / transient failures.
# Resolves (c4-narrow-269): never write a file on a failed fetch; validbte
# all 26 files as JSON with a "products" key before the run is done.
D=~/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots
fetch() { # url outfile
  local url="$1" out="$2" tmp="$out.tmp" attempt code size ok
  for attempt in 1 2 3; do
    rm -f "$tmp"
    code=$(curl -s --max-time 60 -w "%{http_code}" "$url" -o "$tmp")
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
echo "== B&M =="; fetch "https://barristerandmann.com/products.json?limit=250" "barristerandmann_products_2026-12-02fs.json" || fail=1
echo "== CL =="; fetch "https://chatillonlux.com/products.json?limit=250" "chatillonlux_products_2026-12-02fs.json" || fail=1
echo "== BlackShip =="; fetch "https://blackshipgroomingco.com/products.json?limit=250" "blackshipgroomingco_products_2026-12-02fs.json" || fail=1
echo "== BattleBros =="; fetch "https://battlebrothers.com/products.json?limit=250" "battlebrothers_products_2026-12-02fs.json" || fail=1
echo "== HoM =="; fetch "https://houseofmammoth.com/products.json?limit=250" "houseofmammoth_products_2026-12-02fs.json" || fail=1
echo "== NA =="
for p in 1 2 3 4 5 6 7; do fetch "https://www.nakedarmor.com/products.json?limit=250&page=$p" "nakedarmor_products_2026-12-02fs_p$p.json" || fail=1; done
echo "== TBS =="; fetch "https://theblackstuff.com/products.json?limit=250" "c304_tbs_products_2026-12-02fs.json" || fail=1
echo "== Maggard =="
# (c4-narrow-310): Nov 22 403-wall recheck — if p1 walls after 3 attempts,
# skip the rest of Maggard rather than grinding 13 more pages against it.
fetch "https://maggardrazors.com/products.json?limit=250&page=1" "maggardrazors_products_2026-12-02fs_p1.json" || { echo "Maggard p1 FAILED — wall persists, skipping p2-p14"; fail=1; }
if [ -f "maggardrazors_products_2026-12-02fs_p1.json" ]; then
  for p in $(seq 2 14); do fetch "https://maggardrazors.com/products.json?limit=250&page=$p" "maggardrazors_products_2026-12-02fs_p$p.json" || fail=1; done
fi
echo "== VALIDATE =="
python3 - <<'EOF'
import json, glob, sys
D = "/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots"
files = sorted(glob.glob(D + "/*2026-12-02fs*.json"))
print("files:", len(files))
bad = []
for f in files:
    try:
        d = json.load(open(f))
        assert "products" in d, "no products key"
    except Exception as e:
        bad.append((f, str(e)))
print("bad:", bad if bad else "none")
sys.exit(1 if bad or len(files) != 27 else 0)
EOF
echo "validate exit: $?"

echo "== COUNT-PLUNGE GUARD (owed method note, 2026-12-01 21:06) =="
python3 - <<'EOF2'
import json, glob, os
D="/home/hatch/workspace/goals/sotd-canonical-product-catalog/hidden_files/watch-snapshots"
def counts(pat):
    n=0
    for f in glob.glob(D+"/"+pat):
        try: n+=len(json.load(open(f)).get("products",[]))
        except Exception: pass
    return n
stores=[("B&M","barristerandmann_products_%s.json"),("CL","chatillonlux_products_%s.json"),
("BlackShip","blackshipgroomingco_products_%s.json"),("BattleBros","battlebrothers_products_%s.json"),
("HoM","houseofmammoth_products_%s.json"),("TBS","c304_tbs_products_%s.json"),
("NA","nakedarmor_products_%s_p*.json"),("Maggard","maggardrazors_products_%s_p*.json")]
for name,pat in stores:
    old=counts(pat%"2026-12-02fr"); new=counts(pat%"2026-12-02fs")
    flag="  *** COUNT PLUNGE >50% — verify before recording delists ***" if old>10 and new<old*0.5 else ""
    print(f"{name}: fr={old} fs={new}{flag}")
EOF2
echo DONE
ls -la *2026-12-02fs* | awk '{print $5, $9}'
exit $fail
