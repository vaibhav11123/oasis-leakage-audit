#!/usr/bin/env bash
# End-to-end regeneration of this run folder. Needs: python3, numpy, scipy, scikit-learn, nibabel, curl.
# Runtime on 1 CPU: download ~45 s, extract1 ~7 min, extract2 ~7 min, prep 3 s, e1e2 2 s, e3 130 s, e5 1 s.
set -euo pipefail
RUN="$(cd "$(dirname "$0")" && pwd)"
D="${OASIS_AUDIT_DATA_ROOT:-$HOME/oasis-audit-data}/dallas"
mkdir -p "$D"/{nii,blk,feat,work} "$D"/work

# 1. inputs: participants table + full T1w inventory of the snapshot
[ -s "$D/participants.tsv" ] || curl -sS -o "$D/participants.tsv" https://s3.amazonaws.com/openneuro.org/ds004856/participants.tsv
# keys.tsv is a 29,008-line inventory of the public bucket; it is not shipped.
[ -s "$RUN/inputs/keys.tsv" ] || { echo "missing $RUN/inputs/keys.tsv: see experiments/07_dallas/README.md"; exit 1; }
cp "$RUN/inputs/keys.tsv" "$D/keys.tsv"

# 2. T1w files for the cohort (wave1, wave2, wave3 when present)
python3 "$RUN/code/mklist.py" "$D"          # writes $D/need.txt from keys.tsv + participants.tsv
cat "$D/need.txt" | xargs -P 12 -I{} sh -c 'f="'"$D"'/nii/$(echo {} | sed "s#ds004856/##; s#/#_#g")"; [ -s "$f" ] || curl -sS --retry 2 -o "$f" "https://s3.amazonaws.com/openneuro.org/{}"'

# 3. preprocessing: world-grid resample + head mask + block-mean 4, then template + affine refine
cd "$D/work" && python3 "$RUN/code/extract1.py" && python3 "$RUN/code/extract2.py"
python3 "$RUN/code/mkmanifest.py" "$D"      # writes $D/work/manifest.csv

# 4. experiments
cd "$RUN/code"
python3 prep.py            # QC gate, PCA(120) fitted on wave-1 rows only
python3 exp_e1e2.py        # rank-1 recovery + identity readouts
python3 exp_e3.py w1w2     # shuffled-label control, wave 1 vs 2
python3 exp_e3.py w1w3     # shuffled-label control, wave 1 vs 3
python3 exp_e5.py          # descriptives

# 5. checksums
cd "$RUN" && sha256sum -c checksums.sha256
