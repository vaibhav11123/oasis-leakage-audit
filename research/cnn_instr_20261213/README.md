# Run cnn_instr_20261213 — instrumented pinned CNN, both arms

Started 2026-12-13 11:16 IST. Device: CPU, one vCPU. Nothing in this package records it: each
`meta.json` carries eighteen fields — arm, fold, train, eval, epochs, batch, batches, lr, torch_seed,
perm_seed, init_state_sha256, layer, preprocessing, score_target, pos, batch_order, secs, done — and
no device field. The device on this line is the run's own statement of where it ran, and claim row
C14 cites this README for it rather than any `meta.json`.
Recipe: the pinned from-scratch CNN of experiments/16_cnn_reconstruction_sweep (64x64 grayscale,
conv 16/32/64 + BN/ReLU/maxpool, GAP, linear 4; Adam 1e-3; batch 64; 3 epochs; unweighted CE;
torch seed 1234; batch order 1000+fold; every fourth slice, 22,672; folds from the repository's
make_splits.py at seed 20261212).

## What is here
- `artifacts/metrics.json` — both arms' cells from the scores that were retained: grouped accuracy
  0.7233 and balanced 0.3455, random 0.7695 and 0.2543, 347 subjects and 22,672 slices in each.
- `artifacts/baseline.json` — the do-nothing line, written by `code/baseline_check.py` from
  `manifest/sample.csv` and the per-fold `slices.npz`: 266 non-demented of 347, so answering
  non-demented for every subject scores 266 of 347 at 0.7665706051873199 accuracy and balanced
  accuracy 0.25. The random arm scores 267 of 347, one above it, per class 266 / 1 / 0 / 0; the
  grouped arm scores 251, fifteen below it, per class 223 / 26 / 2 / 0.
- `artifacts/row8_cancellation.json`, `artifacts/control_A_mask_probe.json`,
  `artifacts/control_B_frozen_edits.json`, `artifacts/verify_attr.json` — the row 8 comparison
  against history, the mask-only probe, the frozen-CNN matched edits, and the attribution
  verification.
- `artifacts/{grouped,random}_0..4/meta.json` — ten files, one fit per fold: config, init-state
  sha256, batch order and its sha256, first loss and first update, layer name, preprocessing and
  seconds. No device field, as above.
- `artifacts.sha256`, `LIMIT.md`, `README.md`, `row6_starter_split.py`, and `code/`.

Not in this package and not shipped with the tree: `split/starter_split_seed0.csv`,
`split/starter_split_summary.json`, `checkpoint.pt`, `slices.npz`, `attr_native.npz`,
`attr_up64.npz` and `verify_attr_slice.png`. The per-slice arrays, the checkpoints and the overlay
image were not kept. An earlier draft of this README listed them as though they were here; this
section is the list of what is actually present.

## Code
`code/`: `build_sample.py`, `run1_prep.py` (the repository's, unmodified), `instr_fit.py` (the pinned
loop plus capture), `score_run.py`, `verify_attr.py`, `controls.py`, `fix_up64.py`, `row6_starter_split.py`.

## Not done
The sealed linear mask-control protocol (`docs/pre-registration/pre-registration-probe-mask-control-2026-12-12.md`)
runs on the 258-feature linear model and needs that dump; E15 owns it. Do not extract a second one.

## Do-nothing baseline (added after the fact, from the same saved arrays)
artifacts/baseline.json, produced by code/baseline_check.py from manifest/sample.csv and the
per-fold slices.npz. Subject counts non_demented 266 / very_mild 58 / mild 21 / moderate 2 (347).
Do-nothing classifier (answer non_demented for every subject): 266 correct, accuracy
0.7665706051873199, balanced accuracy 0.25.
random arm: 267 correct (+1), per class 266/1/0/0, balanced 0.2543103448275862 (+0.0043)
grouped arm: 251 correct (-15), per class 223/26/2/0, balanced 0.3454649554921787 (+0.0955)
So the random arm is the do-nothing classifier plus one subject, and the grouped arm is below it
on accuracy while above it on balanced accuracy.

## Stated limit
See LIMIT.md. This probe cannot measure leakage; the random arm is the do-nothing classifier plus
one subject. code/score_run.py now writes the do-nothing baseline inside each cell, which takes
effect on the next run and is not in this run's metrics.json.
