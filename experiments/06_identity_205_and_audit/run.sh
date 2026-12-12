#!/usr/bin/env bash
# Regenerate the documented-panel identity run from an empty directory.
#   bash run.sh RUN_DIR            # full: fetch -> clinical -> features -> experiment
#   bash run.sh RUN_DIR features   # start from features (needs RUN_DIR/raw + data/cohort.json)
#   bash run.sh RUN_DIR experiment # start from experiment (needs RUN_DIR/data/feat.dat)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RUN_DIR="${1:?usage: run.sh RUN_DIR [all|fetch|clinical|features|experiment]}"
STAGE="${2:-all}"
mkdir -p "$RUN_DIR"/{data,out,logs}
# If the caller starts from a later stage, seed the run directory from the shipped data.
for f in clinical.xlsx feat.dat cohort.json; do
  [ -f "$RUN_DIR/data/$f" ] || { [ -f "$HERE/data/$f" ] && cp "$HERE/data/$f" "$RUN_DIR/data/$f"; }
done
log(){ echo "[$(date -u +%H:%M:%S)] $*" | tee -a "$RUN_DIR/logs/run.log"; }
if [ "$STAGE" = all ] || [ "$STAGE" = fetch ]; then
  log "fetch: downloading and extracting the OASIS-1 release"
  bash "$HERE/scripts/fetch.sh" "$RUN_DIR" 2>&1 | tee -a "$RUN_DIR/logs/run.log"
fi
if [ "$STAGE" = all ] || [ "$STAGE" = fetch ] || [ "$STAGE" = clinical ]; then
  log "clinical: cohort from the clinical workbook plus acquisition counts"
  python3 "$HERE/scripts/clinical.py" --xlsx "$HERE/data/clinical.xlsx" --raw "$RUN_DIR/raw" --out "$RUN_DIR/data" 2>&1 | tee -a "$RUN_DIR/logs/run.log"
fi
if [ "$STAGE" = all ] || [ "$STAGE" = features ]; then
  log "features: 32x32x16 per raw acquisition, in chunks of 70 people (resumable)"
  for st in $(seq 0 70 204); do
    [ -f "$RUN_DIR/data/feat.dat.done_$st" ] && continue
    python3 "$HERE/scripts/features.py" --raw "$RUN_DIR/raw" --cohort "$RUN_DIR/data/cohort.json" --out "$RUN_DIR/data/feat.dat" --start "$st" --end $((st+70)) 2>&1 | tee -a "$RUN_DIR/logs/run.log"
  done
fi
if [ "$STAGE" = all ] || [ "$STAGE" = experiment ]; then
  log "experiment: gallery mpr-1, probes mpr-2/3/4, six readouts, per-person hits"
  python3 "$HERE/scripts/experiment.py" --feat "$RUN_DIR/data/feat.dat" --cohort "$RUN_DIR/data/cohort.json" --out "$RUN_DIR/out" 2>&1 | tee -a "$RUN_DIR/logs/run.log"
fi
log "environment"
{ echo "date_utc $(date -u +%FT%TZ)"; echo "host $(uname -srm)"; python3 -V
  python3 -c "import numpy,sklearn,scipy,openpyxl;print('numpy',numpy.__version__);print('sklearn',sklearn.__version__);print('scipy',scipy.__version__);print('openpyxl',openpyxl.__version__)"
  echo "seeds: derangement 2000-2004 (recorded per seed in out/controls_deranged.csv); MLP random_state 1000; PCA random_state 0"
} > "$RUN_DIR/out/env.txt" 2>&1
{ sha256sum "$HERE/data/clinical.xlsx" | sed "s|$HERE/data/|data/|"
  [ -f "$RUN_DIR/data/feat.dat" ] && sha256sum "$RUN_DIR/data/feat.dat" | sed "s|$RUN_DIR/|./|"
  [ -f "$RUN_DIR/data/cohort.json" ] && sha256sum "$RUN_DIR/data/cohort.json" | sed "s|$RUN_DIR/|./|"
} >> "$RUN_DIR/out/inputs.sha256"
log "done"
