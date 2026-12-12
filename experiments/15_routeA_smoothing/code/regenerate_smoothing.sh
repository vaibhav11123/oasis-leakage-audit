#!/bin/bash
# Rebuild and re-run the smoothing test from an empty directory, then verify every output
# against the delivered checksums.
#
#   ./regenerate_smoothing.sh [WORKDIR]
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="${1:-$(dirname "$HERE")/regen_smooth_$(date +%Y%m%dT%H%M%S)}"
mkdir -p "$WORK"; WORK="$(cd "$WORK" && pwd)"
echo "== workdir $WORK"

python3 -m pip install --quiet numpy scipy pillow nibabel scikit-learn

mkdir -p "$WORK/raw/hashes" "$WORK/scratch" "$WORK/slicecache" "$WORK/run"
cp "$HERE"/code/*.py "$WORK/run/"

export RAWTAR="$WORK/raw"
export SCRATCH="$WORK/scratch"
export SLICECACHE="$WORK/slicecache"
export CACHELOG="$WORK/slicecache/cache.log"
export MANIFEST="$HERE/inputs/manifest_routeA_162.csv"
export CDRCSV="$HERE/inputs/oasis_cdr.csv"
export SMOOTH_OUT="$WORK/run/smoothing.json"
export FOLDS_OUT="$WORK/run/folds_smoothing.csv"

echo "== 1. the 12 release discs, hash-verified"
cd "$WORK/raw"
for i in $(seq 1 12); do
  f="oasis_cross-sectional_disc${i}.tar.gz"
  want=$(grep "  $f\$" "$HERE/inputs/disc_sha256.txt" | awk '{print $1}')
  got=""
  [ -s "$f" ] && got=$(sha256sum "$f" | awk '{print $1}')
  if [ "$got" != "$want" ]; then
    rm -f "$f"
    curl -sS --retry 5 -C - -o "$f" "https://download.nrg.wustl.edu/data/$f"
    got=$(sha256sum "$f" | awk '{print $1}')
    [ "$got" = "$want" ] || { echo "HASH MISMATCH $f"; exit 1; }
    echo "fetched and verified $f"
  else
    echo "already present and verified $f"
  fi
done

echo "== 2. native-slice cache"
cd "$WORK/run" && python3 -u cache_slices.py

echo "== 3. verify the cache against the slices the run consumed"
cd "$WORK/slicecache"
sha256sum -c "$HERE/inputs/cache_sha256.txt"

echo "== 4. the sigma sweep and the untouched-half test"
cd "$WORK/run"
python3 -u smoothing_run.py
python3 -u write_folds.py

echo "== 5. verify outputs"
for f in smoothing.json folds_smoothing.csv; do
  want=$(grep "  out/$f\$" "$HERE/out/checksums.sha256" | awk '{print $1}')
  got=$(sha256sum "$WORK/run/$f" | awk '{print $1}')
  if [ "$want" = "$got" ]; then echo "OK   $f"; else echo "DIFF $f  want $want got $got"; fi
done
echo "== done"
