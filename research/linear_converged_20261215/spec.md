# linear_converged_20261215

## 1. Question

Does raising the linear arm's iteration cap above 200 move the four cells that open the report,
and do the fits converge at the specified solver tolerance when the budget stops binding?

## 2. Population

The verified export `ninadaithal/imagesoasis` version 1, sha256
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1ecec5c9b3d0`: 86,437 slices, 347 patients,
1,417 series, four classes. Manifest and folds from the repository's own builders, unmodified,
five folds at seed 20261212.

## 3. Recipe

Identical to `linear_fresh_20261215` except `max_iter`: 16x16 grayscale /255, multinomial
logistic regression, lbfgs, C = 1.0, tol = 1e-4, max_iter 1000, n_jobs 1, no learned
preprocessing, patient prediction is the mean probability then argmax.

## 4. Statistic

Patient-level and image-level accuracy, balanced accuracy, class support and per-class recall;
exact McNemar on paired patient correctness; percentile bootstrap over patients, 2,000 draws,
seed 20261212, resampling within class with the same patients in both arms; patient-by-patient
confusion matrices against the 200-iteration run.

## 5. Decision rule, fixed before the fit

- Check the existing C = 1.0 / lbfgs / 1000 point for per-fold convergence evidence before fitting
  anything. If the evidence is absent, cold-fit all ten folds in a fresh state directory.
- Require every fold in both arms to stop below the cap with no `ConvergenceWarning`. If any fold
  fails, raise the cap for both arms and rerun both.
- Choose the cap from training convergence alone, with no scoring looked at.
- The converged run replaces the 200-iteration run in the report, the figures and the claim
  ledger, whatever it produces, and the difference between the two is reported.

## 6. Values

Recorded after the run in `results/cells.json`, with the convergence evidence in
`results/convergence.json` and the comparison in `results/compare_200_vs_converged.json`.

## Declared values

| value | declared | file |
| --- | --- | --- |
| `cells.slice_random.patient_level.accuracy` | 0.8300 | `results/cells.json` |
| `cells.slice_random.patient_level.balanced_accuracy` | 0.5279 | `results/cells.json` |
| `cells.patient_grouped.patient_level.accuracy` | 0.7666 | `results/cells.json` |
| `cells.patient_grouped.patient_level.balanced_accuracy` | 0.2736 | `results/cells.json` |
| `cells.slice_random.slice_level.accuracy` | 0.8329 | `results/cells.json` |
| `cells.slice_random.slice_level.balanced_accuracy` | 0.5417 | `results/cells.json` |
| `cells.patient_grouped.slice_level.accuracy` | 0.7546 | `results/cells.json` |
| `cells.patient_grouped.slice_level.balanced_accuracy` | 0.2997 | `results/cells.json` |
| `mcnemar.slice_random_only_right` | 22 | `results/cells.json` |
| `inflation.patient_level_accuracy_points` | 6.34 | `results/cells.json` |
| `inflation.patient_level_balanced_points` | 25.43 | `results/cells.json` |
| `max_n_iter` | 294 | `results/convergence.json` |
| `min_n_iter` | 219 | `results/convergence.json` |
| `cap` | 1000 | `results/convergence.json` |
| `tol` | 0.0001 | `results/convergence.json` |
