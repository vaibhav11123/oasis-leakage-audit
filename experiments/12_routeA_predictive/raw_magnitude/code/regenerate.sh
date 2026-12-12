#!/bin/bash
# Regenerate the whole RAW arm from an empty directory and verify it reproduces the
# delivered numbers bit for bit.
#
#   ./regenerate.sh [WORKDIR]
#
# WORKDIR defaults to a new sibling directory. Nothing in the run folder is written.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="${1:-$(dirname "$HERE")/regen_$(date +%Y%m%dT%H%M%S)}"
mkdir -p "$WORK"; WORK="$(cd "$WORK" && pwd)"
echo "== workdir $WORK"

python3 -m pip install --quiet numpy scipy pillow nibabel scikit-learn

mkdir -p "$WORK/raw/hashes" "$WORK/scratch" "$WORK/run/volraw"
cp "$HERE"/code/*.py "$WORK/run/"

export RAWROOT="$WORK/raw/extracted"
export RAWTAR="$WORK/raw"
export SCRATCH="$WORK/scratch"
export VOLRAW="$WORK/run/volraw"
export MANIFEST="$HERE/inputs/manifest_routeA_162.csv"
export EXPORT_NPZ="$HERE/inputs/features_12cubed_routeA.npz"
export DRIVERLOG="$WORK/run/driver.log"
export RESULTS="$WORK/run/results_raw.json"
export PERPERSON_RAW="$WORK/run/per_person_raw.csv"
export PERPERSON="$WORK/run/per_person_both.csv"
export EXPORT_PROBE="$WORK/run/export_probe.json"

echo "== 1. inputs: 12 OASIS-1 cross-sectional release discs, hash-verified"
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

echo "== 2. features from native RAW voxels"
cd "$WORK/run" && python3 -u driver.py

echo "== 3. probes"
python3 -u run_raw.py
python3 -u dump_per_person.py
python3 -u run_export.py

echo "== 4. verify against the delivered checksums"
cd "$WORK/run"
for f in results_raw.json per_person_raw.csv per_person_both.csv export_probe.json; do
  want=$(grep "  out/$f\$" "$HERE/out/checksums.sha256" | awk '{print $1}')
  got=$(sha256sum "$f" | awk '{print $1}')
  if [ "$want" = "$got" ]; then echo "OK   $f"; else echo "DIFF $f  want $want got $got"; fi
done
echo "== done"
