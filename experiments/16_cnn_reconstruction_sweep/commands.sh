#!/usr/bin/env bash
# Every command that produced this folder, in order. Seeds and budgets are literal.
set -x
export OASIS_AUDIT_DATA_ROOT=/downloads/exposure-root
ZIP=/downloads/data/imagesoasis.zip

# input: fetch and hash
curl -sSL -o $ZIP "https://www.kaggle.com/api/v1/datasets/download/ninadaithal/imagesoasis"
sha256sum $ZIP   # 441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0

# manifest, folds, decode
python3 code/manifest_from_zip.py
python3 code/run1_folds.py
python3 code/run1_prep.py 100

# run one: 2 arms x 5 folds, resumable, ~95 s per fit
for arm in grouped random; do for f in 0 1 2 3 4; do
  python3 code/run1_fit.py --fold $f --arm $arm --budget 100
done; done
(cd code && python3 run1_collect.py)

# run two: the delivered 09 code, unmodified
mkdir -p /downloads/exposure-root/kaggle /downloads/exposure-root/exposure/work/state
ln -sf $ZIP /downloads/exposure-root/kaggle/imagesoasis.zip
cd /downloads/repo/oasis-leakage-audit
python3 experiments/09_exposure_control/prep.py
python3 experiments/09_exposure_control/build_folds.py
for s in 0 1 2; do for t in A0 A1 A2 A3 A4 B0 B1 B2 B3 B4; do
  python3 experiments/09_exposure_control/run_all.py --tasks $t --budget 95 --seed $s
done; done
cd /downloads/exposure-root/exposure/work && python3 /downloads/repo/oasis-leakage-audit/experiments/09_exposure_control/analyze3.py
cd /downloads/oasis-rebuild-2026-12-12 && python3 code/run2_score.py

# sweep, factor by factor (one fit per call; the machine has one CPU)
for f in 0 1 2 3 4; do for a in grouped random; do
  python3 code/run_sweep_fit.py --pop full --seed 1234 --epochs 1 --arm $a --fold $f --budget 100
  python3 code/run_sweep_fit.py --pop full --seed 1234 --epochs 2 --arm $a --fold $f --budget 100
  python3 code/run_sweep_fit.py --pop full --seed 1234 --epochs 5 --arm $a --fold $f --budget 110
done; done
(cd code && python3 budget_probe.py)

for c in 32-64-128 16-32-64-128; do for a in grouped random; do for f in 0 1 2 3 4; do
  python3 code/capacity_fit.py --capacity $c --arm $a --fold $f --budget 110
done; done; done
(cd code && python3 capacity_score.py)

for s in 20261212 7 4242 9001; do for a in grouped random; do for f in 0 1 2 3 4; do
  python3 code/run_sweep_fit.py --pop full --seed $s --epochs 3 --arm $a --fold $f --budget 100
done; done; done
(cd code && python3 seed_sweep_score.py)

for s in 1234 20261212 7 4242 9001; do for f in 0 1 2 3 4; do
  python3 code/run_sweep_fit.py --pop sample --seed $s --epochs 3 --arm random --fold $f --budget 95
done; done

# exports and the complete table
python3 code/unpack_exports.py
(cd code && python3 final_table.py)

# packaging
sha256sum -c checksums.sha256
OASIS_ZIP=$ZIP ./regenerate.sh /tmp/regen-oasis
