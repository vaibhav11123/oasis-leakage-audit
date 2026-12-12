# ON-Harmony scanner identity run, 2026-12-12

OpenNeuro ds004712 v2.0.1 (ON-Harmony), CC0, no account. 20 participants, 165 T1w
volumes, 3T, 1 mm isotropic, defaced whole heads. Eight scanner instances at five
sites, three vendors; six scanners per person.

Feature pipeline: the repository's `experiments/08_onharmony` scripts, unchanged
(`scripts/extract.py` -> `scripts/register3.py` -> `scripts/analysis.py`), plus one
added readout (`scripts/pair_sim.py`, `scripts/pair_sim_extra.py`) that scores pairs
by same-person versus different-person cosine in the same frozen feature space.

## What this run reproduces, before anything new

Frozen readouts on a fresh download: cross-scanner 1-NN 0.5292 at n=20 (chance 0.05,
mean rank of the true match 3.46 of 20); phase A 0.4767; phase B 0.5567; same-scanner
reference 0.6889; paired cross 0.500; drop +0.1889 [0.011, 0.352]; shuffled-label
control 0.044; derangement 0.033. These match the published 08_onharmony table to the
digit, so the pipeline here is the frozen one.

## Pair readout (new)

Cross-scanner, four shared scanners, 12 ordered pairs, n=20: same-person mean cosine
+0.328 [0.250, 0.408], different-person -0.232, contrast +0.560 [0.495, 0.623],
AUC 0.925 [0.892, 0.955].

Matched design, gallery held fixed, 9 people with genuine repeats:
same-scanner same +0.553 [0.310, 0.783], contrast +0.702 [0.448, 0.943], AUC 0.917
[0.821, 0.991]; cross-scanner same +0.376 [0.213, 0.541], contrast +0.484 [0.318,
0.654], AUC 0.850 [0.697, 0.957]. Paired drop over the 9 people: same-similarity
+0.178 [-0.057, +0.420], contrast +0.219 [-0.023, +0.458], AUC +0.067 [-0.079,
+0.249]. Every interval covers zero.

By vendor: same-vendor pairs (4) mean same cosine +0.790, AUC 0.984; different-vendor
pairs (8) +0.097, AUC 0.896. Vendor and institution are confounded across these pairs.
GE scanners appear only in the phase arms (n=10) and are where the match nearly fails:
AUC 0.556-0.844 depending on direction.

Permutation control: shuffled query labels, 25 seeds per ordered pair, 6000 draws,
mean AUC 0.494 against 0.5.

## What could not carry, and why

- The OASIS pipeline's brain-extracted, atlas-registered space is unavailable on this
  machine (no FSL, no ANTs). This arm registers defaced whole heads rigidly to a study
  mean template built from 20 OXF1PRI first sessions, then samples a 4 mm grid. Skull,
  scalp and neck remain in the features; nothing here says which anatomy carries the
  match.
- The frozen PCA is fitted on the gallery rows (20 images, 19 components). Fitted on
  all 165 volumes instead, the cross-scanner contrast is 0.000 and the AUC 0.505, so
  the result is conditional on the gallery-fit choice. Both are recorded
  (`cross_4shared` and `cross_4shared_pca_all` in `pair_sim.json`).
- `scripts/register3_resumable.py` is the frozen `register3.py` with two execution
  changes only: outputs written to a temporary name and renamed (so a time-limited
  shell cannot leave a partial file), and a wall-clock budget that stops the loop
  between volumes. The registration itself is untouched.

## Files

- `results.json`, `predictions.csv`, `predictions_repeats.csv` - frozen analysis.
- `pair_sim.json` - the pair readout, per person and per ordered scanner pair.
- `manifest_sessions.csv` - 165 rows: subject, session, scanner, vendor, model, TR/TE/TI/FA,
  series, institution, sha256, registration parameters and NCC.
- `inputs_sha256.txt` - sha256 of all 165 volumes and all 165 sidecars.
- `analysis.log`, `environment.txt`, `commands.sh`, `checksums.sha256`.
- `scripts/` - every script, including the frozen three.

## Regenerate

    export OASIS_AUDIT_DATA_ROOT=/path/to/root     # images under $ROOT/onharmony/img
    bash commands.sh

Downloads 165 T1w volumes and sidecars from https://s3.amazonaws.com/openneuro.org/ds004712/,
then extract (~36 s), register (~4 min on 1 CPU), analysis (~45 s), pair readout (~20 s).
