#!/bin/bash
# Rebuild and re-run the pre-registered cross-person magnitude test from an empty
# directory, then verify every output against the delivered checksums.
#
#   ./regenerate_predictive.sh [WORKDIR]
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="${1:-$(dirname "$HERE")/regen_pred_$(date +%Y%m%dT%H%M%S)}"
mkdir -p "$WORK"; WORK="$(cd "$WORK" && pwd)"
echo "== workdir $WORK"

python3 -m pip install --quiet numpy scipy pillow nibabel scikit-learn

mkdir -p "$WORK/raw/hashes" "$WORK/scratch" "$WORK/volraw" "$WORK/run"
cp "$HERE"/code/*.py "$WORK/run/"

export RAWROOT="$WORK/raw/extracted"
export RAWTAR="$WORK/raw"
export SCRATCH="$WORK/scratch"
export VOLRAW="$WORK/volraw"
export MANIFEST="$HERE/inputs/manifest_routeA_162.csv"
export EXPORT_NPZ="$HERE/inputs/features_12cubed_routeA.npz"
export DRIVERLOG="$WORK/run/driver.log"
export PRED_OUT="$WORK/run/predictive.json"

echo "== 1. the 12 release discs, hash-verified"
cd "$WORK/raw"
for i in $(seq 1 12); do
  f="oasis_cross-sectional_disc${i}.tar.gz"
  [ -s "$f" ] || curl -sS --retry 5 -C - -o "$f" "https://download.nrg.wustl.edu/data/$f"
done
cd "$WORK"
sha256sum -c "$HERE/inputs/disc_sha256.txt"

echo "== 2. RAW features from native voxels"
cd "$WORK/run" && python3 -u driver.py

echo "== 3. verify the feature files against the ones the run consumed"
cd "$WORK/volraw"
sha256sum -c "$HERE/inputs/volraw_sha256.txt"

echo "== 4. the pre-registered test"
cd "$WORK/run"
python3 -u predictive.py

echo "== 5. verify outputs"
for f in predictive.json folds.csv predictions_oos.csv; do
  want=$(grep "  out/$f\$" "$HERE/out/checksums.sha256" | awk '{print $1}')
  got=$(sha256sum "$f" | awk '{print $1}')
  if [ "$want" = "$got" ]; then echo "OK   $f"; else echo "DIFF $f  want $want got $got"; fi
done
echo "== done"
