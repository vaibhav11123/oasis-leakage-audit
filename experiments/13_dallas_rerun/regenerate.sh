#!/usr/bin/env bash
# End-to-end regeneration of this run folder from an EMPTY data root.
#
#   ./regenerate.sh /path/to/empty/root        (default: /tmp/dallas-regen)
#
# Needs python3 with numpy, scipy, scikit-learn, nibabel and curl. No account, no
# credential: ds004856 is CC0 and served over plain HTTPS.
#
# The tree's own regenerate.sh calls extract1/extract2 once each, but both scripts carry a
# hard 95-second self-limit and are written to resume; the original run (commands.log in the
# run folder) took four passes for T1 and three for T2. This script therefore loops each
# extract stage until its output count is reached. Every stage is skipped when its outputs
# already exist, so re-invoking this script after an interruption continues where it stopped.
#
# Order matters and reproduces the original: the T1 volumes are the only ones in nii/ while
# extract1.py and extract2.py run, because extract1.py globs nii/*.nii.gz and would otherwise
# pull T2 volumes into the T1 blocks and into the T1 template. T2 volumes arrive afterwards.
set -uo pipefail
RUN="$(cd "$(dirname "$0")" && pwd)"
ROOT="${1:-${OASIS_AUDIT_DATA_ROOT:-/tmp/dallas-regen}}"
export OASIS_AUDIT_DATA_ROOT="$ROOT"
# the scripts carry a path shim that imports oasis_audit.paths from <tree>/src;
# this run folder carries that one file, so put it on the path.
export PYTHONPATH="$RUN/src${PYTHONPATH:+:$PYTHONPATH}"
D="$ROOT/dallas"
CODE="$RUN/code"
S3=https://s3.amazonaws.com/openneuro.org
mkdir -p "$D"/nii "$D"/blk "$D"/feat "$D"/blk_t2 "$D"/feat_t2 "$D"/work
echo "== data root $D"


# ---- 1. inputs -------------------------------------------------------------
[ -s "$D/participants.tsv" ] || curl -sS -o "$D/participants.tsv" "$S3/ds004856/participants.tsv"
echo "d739c81d5728d2f2968f30dfcaeef1320f1f3d435f2c42ea26be2286ca239c75  $D/participants.tsv" \
  | sha256sum -c - || { echo "participants.tsv does not match the run"; exit 1; }
[ -s "$D/keys.tsv" ] || cp "$RUN/inputs/keys.tsv" "$D/keys.tsv"
echo "c7f789a2d31851dbaa96a1c0422caaa127069177fac3b24fada8916c4bded56d  $D/keys.tsv" \
  | sha256sum -c - || { echo "keys.tsv does not match the run"; exit 1; }

# ---- 2. lists --------------------------------------------------------------
[ -s "$D/need.txt" ]   || python3 "$CODE/mklist.py" "$D"
[ -s "$D/need_t2.txt" ]|| python3 "$CODE/mklist_t2.py" "$D"

# ---- 3. T1 download (412 volumes) -----------------------------------------
n=$(ls "$D"/nii/*T1w.nii.gz 2>/dev/null | wc -l)
if [ "$n" -lt 412 ]; then echo "== downloading T1w: $n/412 present"; export DALLAS="$D"; cat "$D/need.txt" | xargs -P 12 -I{} "$CODE/dl.sh" {}; fi
echo "== T1w on disk: $(ls "$D"/nii/*T1w.nii.gz | wc -l)"

# ---- 4. T1 preprocessing (resumable passes) -------------------------------
while [ "$(ls "$D"/blk/*.npy 2>/dev/null | wc -l)" -lt 412 ]; do
  ( cd "$D/work" && python3 "$CODE/extract1.py" ) || exit 1
done
while [ "$(ls "$D"/feat/*.npy 2>/dev/null | wc -l)" -lt 412 ]; do
  ( cd "$D/work" && python3 "$CODE/extract2.py" ) || exit 1
done

# ---- 5. manifest, feature space, T1 experiments ---------------------------
[ -s "$D/work/manifest.csv" ] || python3 "$CODE/mkmanifest.py" "$D"
[ -s "$D/work/Z.npy" ]        || ( cd "$D/work" && python3 "$CODE/prep.py" )
[ -s "$D/work/e1e2_summary.json" ] || ( cd "$CODE" && python3 exp_e1e2.py )
[ -s "$D/work/e3_w1w2.json" ]      || ( cd "$CODE" && python3 exp_e3.py w1w2 )
[ -s "$D/work/e3_w1w3.json" ]      || ( cd "$CODE" && python3 exp_e3.py w1w3 )
[ -s "$D/work/e5_summary.json" ]   || ( cd "$CODE" && python3 exp_e5.py )

# ---- 6. T2 download (248 volumes) ----------------------------------------
n=$(ls "$D"/nii/*T2w.nii.gz 2>/dev/null | wc -l)
if [ "$n" -lt 248 ]; then echo "== downloading T2w: $n/248 present"; export DALLAS="$D"; cat "$D/need_t2.txt" | xargs -P 12 -I{} "$CODE/dl.sh" {}; fi
echo "== T2w on disk: $(ls "$D"/nii/*T2w.nii.gz | wc -l)"

# ---- 7. T2 preprocessing and experiments ---------------------------------
while [ "$(ls "$D"/blk_t2/*.npy 2>/dev/null | wc -l)" -lt 248 ]; do
  python3 "$CODE/extract1_t2.py" || exit 1
done
while [ "$(ls "$D"/feat_t2/*.npy 2>/dev/null | wc -l)" -lt 248 ]; do
  python3 "$CODE/extract2_t2.py" || exit 1
done
[ -s "$D/work/manifest_t2.csv" ]   || python3 "$CODE/mkmanifest_t2.py" "$D"
[ -s "$D/work/prep_t2_meta.json" ] || ( cd "$CODE" && python3 prep_t2.py )
[ -s "$D/work/T2_arm2_2S.json" ]   || ( cd "$CODE" && python3 exp_t2.py arm2 )
[ -s "$D/work/T2_arm1.json" ]      || ( cd "$CODE" && python3 exp_t2.py arm1 )
[ -s "$D/work/matched86.json" ]    || ( cd "$CODE" && python3 matched.py )

# ---- 8. input hashes, then the check against this run folder -------------
( cd "$D" && sha256sum nii/*.nii.gz ) > "$D/work/inputs_sha256.txt"
echo "== input volumes hashed: $(wc -l < "$D/work/inputs_sha256.txt")"
echo "== comparing outputs against $RUN/outputs.sha256"
( cd "$D" && sha256sum -c "$RUN/outputs.sha256" ) | tee "$D/work/checksum_check.txt"
echo "== done"
