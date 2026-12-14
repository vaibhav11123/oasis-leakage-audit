# linear_settings_sweep_20261214

## 1. Question

The published linear 16x16 arm's classifier settings were never recorded: its regularisation, solver
and iteration budget are all open. `research/linear_arm_rerun_20261214` fixed them at one point and
missed the published cells by 2.6 and 6.6 points on the leaky arm. This sweep asks whether any
setting on a stated grid lands on the published cells, how many do, and whether the leak's direction
holds across the whole grid.

This is the one probe in the tree that searches rather than tests a fixed recipe, and it says so:
the grid below was written before any fit ran, and every point on it is reported.

## 2. Population

As `research/linear_arm_rerun_20261214`: the verified Kaggle export `441c7790`, all 86,437 slices,
16x16 grayscale, the repository's folds at seed 20261212, mean softmax within subject, subject level.
The feature matrix and the folds are that probe's work directory, unchanged.

## 3. Grid

Regularisation C in 0.01, 0.1, 1.0, 10.0. Solver in `lbfgs` (multinomial) and `liblinear`
(one-against-rest). Iteration budget in 200 and 1000. Sixteen points, each fitted on both arms and
all five folds: 160 fits.

## 4. Statistic and rule, fixed before the run

Subject accuracy, balanced accuracy and per-class recall for both arms, the exact McNemar on paired
subject correctness, and both inflations, at every point on the grid.

- A **hit** is all four cells within 0.005 of the published values, 0.859 / 0.606 slice-random and
  0.755 / 0.277 patient-grouped, with the McNemar counts exactly 36 vs 0. A hit means those settings
  reproduce the published cells; it does not mean they are the settings the original run used.
- A **near hit** is all four cells within 0.01, whatever the McNemar.
- **Underdetermined** means more than one point is a hit.
- The **direction** question is whether the accuracy inflation is positive at every point on the grid.

## 5. What follows from each outcome

- One hit: N07 can become a path row backed by that point's shipped arrays, with the setting named.
- More than one hit: the published cell is underdetermined by the record, which is the finding, and no
  single setting may be presented as the original.
- No hit: N07 keeps its declaration, and this file is the record of exactly which settings were tried.

## 6. Values

Recorded after the run in `results/sweep_cells.json`.
