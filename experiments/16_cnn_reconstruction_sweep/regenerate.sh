#!/usr/bin/env bash
# Regenerate every table in this run folder from the public Kaggle export and the
# shipped per-slice probability exports. Tested by the run owner from a fresh empty
# directory in the full package; this copy differs only in that manifest/ is not
# shipped and is rebuilt by code/manifest_from_zip.py.
#
#   OASIS_ZIP=/path/to/imagesoasis.zip ./regenerate.sh [workdir]
#
# Fit stages are NOT re-run by default: 165 fits cost about four hours on one CPU.
# Set REFIT=1 to also re-run them from scratch (code/run_sweep_fit.py, capacity_fit.py).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="${1:-/tmp/regen-oasis}"
export OASIS_ZIP="${OASIS_ZIP:-/downloads/data/imagesoasis.zip}"

echo "== input: $OASIS_ZIP"
ls -l "$OASIS_ZIP"
H=$(sha256sum "$OASIS_ZIP" | cut -d' ' -f1)
if [ "$H" != "441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0" ]; then
  echo "FAIL: input hash $H is not the documented export"; exit 1
fi
echo "   sha256 ok, 1,322,017,985 bytes expected"

echo "== fresh directory: $WORK"
rm -rf "$WORK"; mkdir -p "$WORK"
cp -r "$HERE"/code "$HERE"/predictions "$HERE"/results "$HERE"/SWEEP.md "$HERE"/RUNBOOK.md "$HERE"/commands.sh "$HERE"/inputs.sha256 "$WORK"/
cd "$WORK"

echo "== rebuild the derived arrays from the zip"
python3 code/manifest_from_zip.py
python3 code/run1_folds.py > /dev/null
python3 code/run1_prep.py 100

echo "== restore the per-slice exports and re-score every table"
python3 code/unpack_exports.py
cd code
python3 run1_collect.py > /dev/null
python3 budget_probe.py > /dev/null
python3 capacity_score.py > /dev/null
python3 seed_sweep_score.py > /dev/null
python3 final_table.py > /dev/null
cd ..

echo "== compare against the shipped tables"
python3 code/compare_tables.py "$HERE/results" results
python3 - <<'PY'
import json
for f in ("run1_cells", "run2_cells", "budget_probe", "capacity_probe", "seed_sweep"):
    a = json.load(open(f"../oasis-reference/{f}.json")) if False else None
print("run one cells:", json.load(open("results/run1_cells.json"))["cells"])
print("run two E01:", json.load(open("results/run2_cells.json"))["seed_averaged"])
PY
echo "== done: every table in results/ was rebuilt in $WORK"
