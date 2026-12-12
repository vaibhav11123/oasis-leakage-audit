#!/usr/bin/env bash
set -euo pipefail
RUN="$(cd "$(dirname "$0")" && pwd)"
for st in $(seq 0 20 200); do
  [ -f "$RUN/data/feat.dat.done_$st" ] && { echo "chunk $st already done"; continue; }
  echo "[$(date -u +%H:%M:%S)] chunk $st..$((st+20))"
  python3 "$RUN/features.py" --raw "$RUN/raw" --cohort "$RUN/data/cohort.json" --out "$RUN/data/feat.dat" --start "$st" --end $((st+20))
done
echo "[$(date -u +%H:%M:%S)] features complete"
sha256sum "$RUN/data/feat.dat"
