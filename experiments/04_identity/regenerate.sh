#!/usr/bin/env bash
# Regenerate this folder from an empty directory.
#   bash regenerate.sh RUN_DIR
# Delivered 06 protocol: experiment.py on a feat.dat built by the disc chain.
# Reconstruction: the 40 reliability sessions from the public mirror, the validated
# feature chain, then identity_2afc.py.  Needs the panel feat.dat + cohort.json
# (built by experiments/11_official_mlp_rebuild/regenerate.sh) for the stranger control.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RUN="${1:?usage: regenerate.sh RUN_DIR}"
PANEL="${PANEL:-${OASIS_AUDIT_DATA_ROOT:-$HOME/oasis-audit-data}/runs/official_mlp_20261212}"
mkdir -p "$RUN"/{data,out,logs,feat_rel,relvol}
BASE=https://huggingface.co/datasets/ProbioticFarmer/oasis-1-lab-processed/resolve/main
log(){ echo "[$(date -u +%FT%TZ)] $*" | tee -a "$RUN/logs/run.log"; }
for f in experiment.py feat_nifti.py identity_2afc.py; do cp "$HERE/$f" "$RUN/$f"; done
cp "$PANEL/data/feat.dat" "$PANEL/data/cohort.json" "$RUN/data/"
log "delivered 06 protocol"
python3 "$RUN/experiment.py" --feat "$RUN/data/feat.dat" --cohort "$RUN/data/cohort.json" --out "$RUN/out"
log "reliability volumes"
curl -sSL -o "$RUN/sessions.parquet" "$BASE/metadata/sessions.parquet"
python3 - "$RUN" <<'PY' > "$RUN/relpaths.txt"
import pandas as pd, json, sys
d = pd.read_parquet(sys.argv[1] + '/sessions.parquet')
rel = set(d.loc[d.is_test_retest_rescan == True, 'subject_id'])
sub = d[d.subject_id.isin(rel) & d.visit.isin(['MR1', 'MR2'])]
paths = []
for r in sub.raw_mprage_paths:
    paths += json.loads(r) if isinstance(r, str) else list(r)
print('\n'.join(sorted(set(paths))))
PY
cat "$RUN/relpaths.txt" | xargs -P 8 -I{} sh -c "out='$RUN'/relvol/\$(basename {}); [ -s \"\$out\" ] && exit 0; curl -sSL --retry 3 -o \"\$out.tmp\" '$BASE/{}' && mv \"\$out.tmp\" \"\$out\" || rm -f \"\$out.tmp\""
log "container check: the mirror volume through the chain against the disc-built row"
python3 - "$RUN" <<'PY'
import numpy as np, sys, os
R = sys.argv[1]
v = np.load(os.path.join(R, "feat_rel", "OAS1_0001_MR1_mpr-1_anon.npy")).astype(int)
old = np.memmap(os.path.join(R, "data/feat.dat"), dtype=np.uint8, mode="r", shape=(205, 4, 32*32*16))
d = int(np.abs(v - old[0, 0].astype(int)).max())
open(os.path.join(R, "out/container_check.txt"), "w").write(
  "OAS1_0001_MR1_mpr-1_anon.nii.gz through feat_nifti.py vs disc-built feat.dat[0,0]: max abs diff %d, identical %s\n" % (d, d == 0))
PY
log "features and the 2AFC reconstruction"
python3 "$RUN/feat_nifti.py" "$RUN/relvol" "$RUN/feat_rel"
python3 "$RUN/identity_2afc.py" "$RUN"
log "done"
