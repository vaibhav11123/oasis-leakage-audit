#!/usr/bin/env bash
# Regenerate Table 2 from an empty directory: fetch the mirror volumes, build the
# feature arrays, run exp2.py unmodified, then the manifest.
#   bash regenerate.sh RUN_DIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RUN="${1:?usage: regenerate.sh RUN_DIR}"
mkdir -p "$RUN"/{wrong_label/vol,wrong_label/feat,wrong_label/out,logs}
export OASIS_AUDIT_DATA_ROOT="$RUN"
BASE=https://huggingface.co/datasets/ProbioticFarmer/oasis-1-lab-processed/resolve/main
log(){ echo "[$(date -u +%FT%TZ)] $*" | tee -a "$RUN/logs/run.log"; }
log "manifest"
curl -sSL -o "$RUN/wrong_label/sessions.parquet" "$BASE/metadata/sessions.parquet"
sha256sum "$RUN/wrong_label/sessions.parquet" | sed "s|$RUN/||" > "$RUN/wrong_label/out/inputs.sha256"
log "volumes: the 205-panel raw acquisitions"
python3 - "$RUN" <<'PY' > "$RUN/volpaths.txt"
import pandas as pd, json, sys
d = pd.read_parquet(sys.argv[1] + '/wrong_label/sessions.parquet')
doc = d[(d.cdr.isin([0.0, 0.5])) & (d.n_raw_mprage_scans >= 3)]
paths = []
for r in doc.raw_mprage_paths:
    paths += json.loads(r) if isinstance(r, str) else list(r)
print('\n'.join(sorted(set(paths))))
PY
cat "$RUN/volpaths.txt" | xargs -P 8 -I{} sh -c "out='$RUN'/wrong_label/vol/\$(basename {}); [ -s \"\$out\" ] && exit 0; curl -sSL --retry 3 -o \"\$out.tmp\" '$BASE/{}' && mv \"\$out.tmp\" \"\$out\" || rm -f \"\$out.tmp\""
log "features"
python3 "$HERE/../../03_wrong_label_adoption/feat.py" 1000000
log "exp2"
python3 "$HERE/../../03_wrong_label_adoption/exp2.py"
log "done"
