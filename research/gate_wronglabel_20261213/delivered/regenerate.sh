#!/usr/bin/env bash
# Rebuild this run from an empty directory.
#   ./regenerate.sh /path/to/target-root
set -euo pipefail
ROOT=${1:?usage: regenerate.sh TARGET_ROOT}
HERE=$(cd "$(dirname "$0")" && pwd)
export OASIS_AUDIT_DATA_ROOT=$ROOT
mkdir -p "$ROOT/vol" "$ROOT/feat" "$ROOT/out"
python3 "$HERE/code/fetch_meta.py"
python3 "$HERE/code/dl.py" 1800
python3 "$HERE/code/feat_run.py" 7200
python3 "$HERE/reproduction/exp2.py" | tee "$HERE/reproduction/output_rerun.txt"
python3 "$HERE/code/gate.py" "$HERE/rerun_out" | tee "$HERE/rerun_out.txt"
python3 "$HERE/code/verify.py"
