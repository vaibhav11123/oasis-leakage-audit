#!/bin/bash
# Exact sequence for this run. python3 with numpy 2.2.6, scipy 1.15.3, scikit-learn 1.7.2, nibabel 5.4.2.
set -e
export OASIS_AUDIT_DATA_ROOT=${OASIS_AUDIT_DATA_ROOT:-/downloads}
W=$OASIS_AUDIT_DATA_ROOT/onharmony; mkdir -p $W/img $W/json $W/feat $W/reg3
# 1. list the bucket (paginated list-type=2, prefix ds004712/) -> keys.txt, then fetch T1w + sidecars
#    (fetch.py in this folder is the downloader used; it skips files already present)
python3 fetch.py 300
sha256sum $W/img/*.nii.gz $W/json/*.json > $W/inputs_sha256.txt
# 2. frozen feature pipeline, unchanged
python3 scripts/extract.py
python3 scripts/register3_resumable.py     # same as register3.py, resumable wrapper
# 3. frozen readouts
python3 scripts/analysis.py                # -> results.json, predictions.csv, predictions_repeats.csv
# 4. pair readout
python3 scripts/pair_sim.py                # -> pair_sim/pair_sim.json
python3 scripts/pair_sim_extra.py          # -> phase arms + vendor grouping, appended
sha256sum -c checksums.sha256
