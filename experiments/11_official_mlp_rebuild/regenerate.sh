#!/usr/bin/env bash
# Regenerate the whole run from an empty directory.
#   bash regenerate.sh RUN_DIR          # full: fetch -> clinical -> features -> train
#   bash regenerate.sh RUN_DIR features # from RUN_DIR/raw + data/cohort.json
#   bash regenerate.sh RUN_DIR train    # from RUN_DIR/data/feat.dat
# Code is copied from this folder; nothing is fetched from a repository.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RUN="${1:?usage: regenerate.sh RUN_DIR [all|fetch|clinical|features|train]}"
STAGE="${2:-all}"
mkdir -p "$RUN"/{data,out,logs,discs,raw}
for f in clinical.py features.py train_mlp.py fetch.sh; do cp "$HERE/$f" "$RUN/$f"; done
log(){ echo "[$(date -u +%FT%TZ)] $*" | tee -a "$RUN/logs/run.log"; }
if [ "$STAGE" = all ] || [ "$STAGE" = fetch ]; then
  log "fetch: twelve OASIS-1 discs, RAW mpr-1..4 only, sha256 recorded, disc deleted"
  bash "$RUN/fetch.sh" "$RUN" 2>&1 | tee -a "$RUN/logs/run.log"
  log "clinical workbook"
  curl -sSL -o "$RUN/data/clinical.xlsx" https://sites.wustl.edu/oasisbrains/files/2024/04/oasis_cross-sectional-5708aa0a98d82080.xlsx
  sha256sum "$RUN/data/clinical.xlsx" | sed "s|$RUN/||" >> "$RUN/out/inputs.sha256"
fi
if [ "$STAGE" = all ] || [ "$STAGE" = fetch ] || [ "$STAGE" = clinical ]; then
  log "clinical: 205-subject documented panel from the release's own workbook"
  python3 "$RUN/clinical.py" --xlsx "$RUN/data/clinical.xlsx" --raw "$RUN/raw" --out "$RUN/data" 2>&1 | tee -a "$RUN/logs/run.log"
  sha256sum "$RUN/data/cohort.json" "$RUN/data/panel.csv" | sed "s|$RUN/||" >> "$RUN/out/inputs.sha256"
fi
if [ "$STAGE" = all ] || [ "$STAGE" = features ]; then
  log "features: 32x32x16 uint8 per raw acquisition, chunks of 20 with completion markers"
  for st in $(seq 0 20 200); do
    [ -f "$RUN/data/feat.dat.done_$st" ] && continue
    python3 "$RUN/features.py" --raw "$RUN/raw" --cohort "$RUN/data/cohort.json" --out "$RUN/data/feat.dat" --start "$st" --end $((st+20)) 2>&1 | tee -a "$RUN/logs/run.log"
  done
  sha256sum "$RUN/data/feat.dat" | sed "s|$RUN/||" >> "$RUN/out/inputs.sha256"
fi
if [ "$STAGE" = all ] || [ "$STAGE" = train ]; then
  log "train: acquisition-level MLP, both splits, subject-aggregated"
  python3 "$RUN/train_mlp.py" --feat "$RUN/data/feat.dat" --cohort "$RUN/data/cohort.json" --out "$RUN/out" 2>&1 | tee -a "$RUN/logs/run.log"
fi
log "done"
