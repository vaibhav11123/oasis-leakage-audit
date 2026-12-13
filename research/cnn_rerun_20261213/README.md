# cnn_rerun_20261213

Ten fits of the from-scratch CNN arm on the documented rebuild recipe, run on 2026-12-13 to
answer one question: do the six claim rows that quote that arm (C01, C02, C05, C06, C07, N10)
reproduce?

They do not. Slice-random 0.8588 accuracy / 0.4892 balanced against the rows' 0.772 / 0.567;
patient-grouped 0.6311 / 0.3272 against 0.775 / 0.285; McNemar 105 vs 26 at p = 1.9e-12 against
49 vs 50 at p = 1.0; inflation +22.77 / +16.20 points against -0.3 / +28.2. Every row is marked
not reproduced in `patches/claim_rows.json`, which carries the original value, the rerun value
and the difference for each.

## What it also found

The rerun does not reproduce the tree's own rebuild either. `experiments/16_cnn_reconstruction_sweep/results/run1_cells.json`
holds 0.8703 / 0.5140, grouped 0.6744 / 0.3312, McNemar 84 vs 16; this run holds 0.8588 / 0.4892,
0.6311 / 0.3272, 105 vs 26. Recipe, seeds, folds, sample, decode and library versions match the
runbook's, and the decode prints the runbook's own `mean 41.86 std 42.05`. What differs is the
box. No fit was repeated here, so this run's own run-to-run variance is unmeasured; that is the
first thing a second run should establish.

## Determinism

The same fit (patient-grouped fold 2, 4,400 eval slices) was run twice more from an empty state, with
everything identical. Both repeats are byte-identical to the fit this probe shipped: max absolute
difference 0.0 over the per-slice probabilities, sha256 `8da84b0186ee1d5a7d5a70b83cb3187754d10ea399f451ede7a63fd70610d9b7` in all three, identical
predicted counts. This box is deterministic run to run, so the gap between the six rows and this run
is not this machine's noise; it is a difference between machines. That is also why the rerun differing
from the tree's own rebuild is a real cross-box disagreement rather than a wobbly number.

## Files

| path | what it is |
| --- | --- |
| `spec.md` | the question, population, statistic, decision rule, falsifier, and the declared values |
| `config.json` | every parameter, the input hash, and the hash of each held per-fit probability file |
| `results/rerun_cells.json` | the cells, intervals, McNemar, inflation, per-class recall and predicted counts |
| `results/held_in_run_archive.sha256` | the ten per-fit probability arrays, hashed and not shipped, under the repository's rule against shipping per-subject predictions |
| `run.py` | re-runs the ten fits from the export with the tree's own code |
| `verify.py` | checks the declared values against `results/rerun_cells.json` and `patches/claim_rows.json` |

## Regenerate

```sh
OASIS_ZIP=/path/to/imagesoasis.zip python3 research/cnn_rerun_20261213/run.py --work /tmp/cnn-rerun
make probe-verify NAME=cnn_rerun_20261213
```

The ten fits took 11 minutes on one vCPU at about 65 s each. `run.py` needs torch; `verify.py`
does not.
