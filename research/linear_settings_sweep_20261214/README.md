# linear_settings_sweep_20261214

A declared grid search over the linear 16x16 arm's three unrecorded settings, run on 2026-12-14 after
`research/linear_arm_rerun_20261214` missed the published cells by 2.6 and 6.6 points at one fixed
setting. The grid was written before any fit ran and every point on it is reported.

## Grid and rule

C in 0.01, 0.1, 1.0, 10.0; solver `lbfgs` (multinomial) and `liblinear` (one-against-rest); iteration
budget 200 and 1000. Sixteen points, 160 fits, both arms and all five folds at each point.

A hit is all four cells within 0.005 of 0.859 / 0.606 (slice-random) and 0.755 / 0.277
(patient-grouped) with the McNemar exactly 36 vs 0. A near hit is all four within 0.01.

## What it found

No hit, and no near hit. The published linear cell is not reproduced by any of the sixteen settings,
so the question of whether it is underdetermined does not arise: nothing on the grid reaches it.

The closest point is C = 10, `lbfgs`, 200 iterations: slice-random 0.8473 / 0.5766 and
patient-grouped 0.7637 / 0.2760, McNemar 29 vs 0. Its four gaps against the published cells are
-0.0117, -0.0294, +0.0087 and -0.0010.

The direction is robust. Accuracy inflation is never negative anywhere on the grid: it is +0.00 at
the two weakest points, where C = 0.01 with `liblinear` collapses both arms to a single predictor and
the McNemar is 0 vs 0, and positive at the other fourteen, from +1.15 to +8.93 points. Balanced
accuracy inflation runs from +0.00 to +43.32. No setting produces a cancellation.

## Files

| path | what it is |
| --- | --- |
| `spec.md` | the question, the grid and the rule, written before the run |
| `config.json` | the grid, the targets, and the observed result with the verdict |
| `results/sweep_cells.json` | all sixteen points: both arms' cells, per-class recall, McNemar, both inflations |
| `results/sweep_subject_predictions.csv.gz` | every point's 347 subject decisions on both arms, which is what every number above recomputes from |
| `results/held_arrays.sha256` | the 160 per-fit probability arrays, hashed and not shipped: 44 MB, and the decisions they produce are the shipped file above |
| `results/manifest.sha256` | the hash of each shipped file |
| `run.py` | refits any missing point, resumable, then scores every point and writes the two files |
| `verify.py` | recomputes every cell, McNemar and inflation from the shipped decisions |

## Regenerate

```sh
python3 research/linear_settings_sweep_20261214/run.py --work /path/to/prepared-linear-work
python3 research/linear_settings_sweep_20261214/verify.py
```

`--work` is a directory prepared by `research/linear_arm_rerun_20261214`; the feature matrix and the
folds are that probe's, unchanged. The 160 fits took about 25 minutes on one CPU, `liblinear` being
the slow half.
