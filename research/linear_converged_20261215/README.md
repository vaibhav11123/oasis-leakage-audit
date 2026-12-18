# linear_converged_20261215

The same linear arm as `linear_fresh_20261215`, with the iteration cap raised to 1000 and
convergence recorded per fold. Everything else is held fixed: the same verified archive, manifest,
folds, features, scaling, multinomial L-BFGS objective, C = 1.0, tol = 1e-4, and software.

This is the run the report should carry.

## 1. Why

All ten fits in `linear_fresh_20261215` stopped at the 200-iteration cap (`n_iter` = 200) with a
`ConvergenceWarning`, so the reported cells came from a truncated optimiser. `max_iter` is the
solver's budget and `tol` is its stopping rule, so the question is whether the cells move when the
budget stops binding.

## 2. What was checked first

The existing settings sweep (`research/linear_settings_sweep_20261214`) contains a C = 1.0 /
lbfgs / 1000 point, so the ticket asked whether its logs establish convergence. They do not. Its
fit call (`run.py`, line 113) constructs `LogisticRegression(C=c, solver=solver, max_iter=iters,
n_jobs=1)` and saves only `idx` and `probs` (line 116): no `n_iter_`, no tolerance, no captured
warning. Its per-point cells file `results/sweep_cells.json` is not in the tree at this revision
(only referenced by `docs/RUNS.md`), and the 160 per-fit arrays it names live under
`/home/sandbox/lin-20261214/sweep`, not here. So that point cannot be shown to be converged and
cannot be reused. All ten folds were cold-fitted here in a fresh state directory.

## 3. Recipe, identical to `linear_fresh_20261215` except the cap

16x16 grayscale /255; multinomial logistic regression, lbfgs, C = 1.0, tol = 1e-4, max_iter 1000,
n_jobs 1; no learned preprocessing; patient prediction is the mean of the four probabilities
across that patient's held-out slices, then argmax. Folds 5 at seed 20261212 from
`experiments/01_four_cells/make_splits.py`, unmodified.

C = 1.0 and L-BFGS are this line of work's choices for the reference baseline, because the
published arm never recorded its regularisation or solver.

## 4. Convergence condition, fixed before the fit

Every fold in both arms must stop below the cap with no `ConvergenceWarning`. If any fold failed,
the cap would be raised for both arms and both rerun. The cap was chosen from training convergence
alone; no scoring was looked at before the check passed.

Result: all ten fits converged to the specified solver tolerance.

| arm | folds | n_iter | cap | tol | warnings |
| --- | --- | --- | --- | --- | --- |
| slice_random | 5 | 219 to 294 | 1000 | 1e-4 | 0 |
| patient_grouped | 5 | 263 to 286 | 1000 | 1e-4 | 0 |

Per-fold `n_iter_`, tolerance, cap, `stopped_below_cap` and every warning are in
`state/convergence.json` (kept with the run; a copy of the summary is in `results/convergence.json`).

## 5. Result

Patient level, 347 patients, supports 266 / 58 / 21 / 2:

| | slice-random | patient-grouped |
| --- | --- | --- |
| accuracy | 0.8300 [0.8040, 0.8559] | 0.7666 [0.7464, 0.7867] |
| balanced accuracy | 0.5279 [0.3649, 0.6930] | 0.2736 [0.2545, 0.2970] |
| per-class recall | 0.9812 / 0.3448 / 0.2857 / 0.5000 | 0.9737 / 0.1207 / 0.0000 / 0.0000 |

Image level, 86,437 slices, supports 67,222 / 13,725 / 5,002 / 488:

| | slice-random | patient-grouped |
| --- | --- | --- |
| accuracy | 0.8329 [0.8163, 0.8506] | 0.7546 [0.7357, 0.7726] |
| balanced accuracy | 0.5417 [0.4358, 0.6502] | 0.2997 [0.2813, 0.3196] |
| per-class recall | 0.9636 / 0.3824 / 0.3473 / 0.4734 | 0.9256 / 0.1878 / 0.0856 / 0.0000 |

Paired McNemar on patient correctness: 22 against 0, p = 4.8e-07.

Inflation, slice-random minus patient-grouped: accuracy 6.34 points [4.03, 8.93] and balanced
accuracy 25.43 points [9.17, 41.60] at patient level; 7.83 points [6.70, 9.02] and 24.20 points
[14.10, 34.26] at image level.

The do-nothing comparator on the same 347 patients is 0.7666 accuracy and 0.2500 balanced
accuracy. The grouped model's accuracy is that line exactly, 266 of 347: 259 of 266 non-demented
patients and 7 of 58 very-mild ones, with zero correct mild and zero correct moderate. The
seven-for-seven trade holds in the converged run.

## 6. Against the 200-iteration run

| | 200 iterations | converged |
| --- | --- | --- |
| slice-random accuracy | 0.8329 | 0.8300 |
| slice-random balanced | 0.5398 | 0.5279 |
| patient-grouped accuracy | 0.7666 | 0.7666 |
| patient-grouped balanced | 0.2736 | 0.2736 |
| McNemar | 23 vs 0 | 22 vs 0 |
| accuracy inflation | 6.63 points | 6.34 points |
| balanced-accuracy inflation | 26.62 points | 25.43 points |

One patient changes prediction in each arm; the grouped confusion matrix is otherwise identical
and the grouped cells do not move at all. The cap cost 0.29 points of accuracy and 1.19 points of
balanced accuracy on the leaky arm, and one subject of the McNemar count. The conclusion is
unchanged: the leak is worth 6.3 accuracy points and 25.4 balanced-accuracy points, and the
grouped model sits on the do-nothing line.

Full confusion matrices for both runs are in `results/compare_200_vs_converged.json`.

## 7. Verification

- All ten fits stopped below the cap with no convergence warning (`results/convergence.json`).
- Coverage and leakage checks identical to the 200-iteration run: one out-of-fold prediction per
  slice per split, identical slice coverage across arms, zero patient overlap fold-vs-train in the
  grouped arm, zero image overlap in either arm.
- `score.py` run from a clean directory holding only the manifest, the two fold files and the ten
  converged arrays reproduces every cell, interval and test identically.
- Confusion matrices compared patient by patient against the verified 200-iteration run.

## 8. Regenerate

```sh
export OASIS_AUDIT_DATA_ROOT="$HOME/oasis-audit-data"
R="$OASIS_AUDIT_DATA_ROOT/linear_fresh_20261215"
python3 research/linear_converged_20261215/run.py fit   --work "$R" --state "$R/state1000" --max-iter 1000
python3 research/linear_converged_20261215/run.py check --state "$R/state1000" --max-iter 1000
python3 research/linear_converged_20261215/score.py --work "$R" --state "$R/state1000" --out "$R/results_converged"
python3 research/linear_converged_20261215/compare.py --a "$R/results" --b "$R/results_converged" \
  --out "$R/results_converged/compare_200_vs_converged.json"
```

Measured on one core: 10 to 13 s per converged fit, ten fits in about two minutes.

## Replay

`replay.py --bundle <state1000_and_score_inputs.tgz>` checks the bundle's sha256, runs `run.py check`
and `score.py` in a temporary directory, and compares the four cells, the per-class counts and the
paired intervals with the committed results. It writes `results/replay_receipt.json`. Zero
differences from a fresh clone; a refit is a separate receipt and has not been run.

## G5: where the per-fold arrays are, and why they are not in Git

Ticket G5 asked for the ten `probs_*.npz` arrays and the `state1000` receipts that `score.py` reads,
which the run kept under the private data root. They were not lost. The run's state directory survived
the 2026-12-15 pause as `state1000_and_score_inputs.tgz`, 3,830,957 bytes, sha256
`8c7d080bfba39e94b2d101358a61d0b11a0f3cdcb0d6e7e8281e9c5c376c5764`, and its own `MANIFEST.sha256`
verifies all 23 files inside it.

`replay.py --bundle` on that file unpacks it, checks the bundle hash, re-runs `run.py check` and
`score.py`, and compares the four cells, the per-class counts and the paired intervals with the
committed results. Run on 2026-12-18: **0 differences**, `compared: cells, bootstrap`.

It is not committed, and that is this repository's rule rather than an omission: the bundle holds one
probability per slice keyed to OASIS subject ids, so it travels with the authorised inputs and stays
out of Git, as `replay.py`'s own docstring says.

What a reader can do without the bundle was verified the same day. Both pinned builders reproduce the
run's inputs byte for byte from the public export:

```sh
export OASIS_ZIP=/path/to/imagesoasis.zip      # 1,322,017,985 bytes, sha256 441c7790...
python3 experiments/16_cnn_reconstruction_sweep/code/manifest_from_zip.py
python3 experiments/01_four_cells/make_splits.py \
  --manifest experiments/16_cnn_reconstruction_sweep/manifest/images.csv \
  --out experiments/16_cnn_reconstruction_sweep/manifest/splits --seed 20261212
```

`images.csv` came back identical to the copy inside the bundle (sha256
`872de93f584fb6dcd26255be00927537b8a58b7dde312881f1005969b3101c2e`, 86,437 slices), and so did both
fold files. The ten fits then take about two minutes on one core, and the arrays they produce are a
cold refit's arrays under the same run id, not a copy of the retained ones; `run.py check` and
`score.py` are the same two commands as in section 8.

## The export hash in `config.json`, corrected 2026-12-18

`config.json` recorded the export's sha256 as a 62-character string,
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1ecec5c9b3d0`, which cannot be a sha256 and does
not match the dataset. The bytes on disk hash to
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`, the value every other run in this
repository records, and the byte count in `config.json` was already right at 1,322,017,985.
`config.json` now carries the full hash with a `sha256_correction` note saying what it replaced.
`spec.md` is left exactly as frozen, typo included, because its hash is the proof it preceded the run.
