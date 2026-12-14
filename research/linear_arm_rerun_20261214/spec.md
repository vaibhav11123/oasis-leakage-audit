# linear_arm_rerun_20261214

## 1. Question

N07 carries the linear arm's per-class recall at subject level, computed from a subject-level
prediction export that is not in this tree and is not on the box. Can the linear 16x16 arm be run
again from the delivered images with every input, parameter, prediction and fitted artefact kept,
so that N07 and the four linear cells are backed by files a reviewer can recompute?

## 2. Population

The verified Kaggle export `ninadaithal/imagesoasis` version 1, sha256
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`: every slice of every 61-slice
series, 86,437 rows, 347 subjects, four classes. The five folds are
`experiments/01_four_cells/make_splits.py` at seed 20261212 as written by
`experiments/16_cnn_reconstruction_sweep/code/run1_folds.py`, under each arm's own fold column.

## 3. Recipe, and what is open in it

16x16 grayscale input (PIL `convert('L')`, bilinear resize), pixels divided by 255, multinomial
logistic regression, lbfgs, C = 1.0, max_iter 200, mean of the per-slice probabilities within
subject then argmax, subject level. The arm's own code is not in this tree and the record does not
fix the classifier's regularisation, solver or iteration budget, so those three are this probe's
choices and are named as such in `config.json`. Everything else follows the documented pipeline.

## 4. Statistic

Subject-level accuracy, balanced accuracy and per-class recall for both arms; the exact McNemar on
paired subject correctness; the two inflations as the difference of the arms.

## 5. Decision rule, fixed before the run

- The probe reproduces the published linear cells if it lands on 0.859 [0.821, 0.896] and
  0.606 [0.441, 0.771] slice-random, 0.755 [0.712, 0.801] and 0.277 [0.254, 0.303] patient-grouped,
  with the McNemar at 36 vs 0. Those are the four cells L01 to L04 and the test L09.
- If it does not land on them, it reports what it produced and the difference, and no published
  number changes on its authority. The per-class recalls it produces become the retained artefact
  behind N07 only if they land on the published recalls; otherwise N07 keeps its declaration and
  the difference is recorded.

## 6. Values

Recorded after the run in `results/cells.json`.
