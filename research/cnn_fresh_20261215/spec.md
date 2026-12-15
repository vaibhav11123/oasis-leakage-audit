# Probe: cnn_fresh_20261215

Status: pre-registered. Run date 2026-12-15.

## 1. Question

Can the four-cell comparison be produced by a run whose every input, fold, checkpoint and
out-of-fold prediction is retained, with two commands that separate fitting from scoring, so the
table regenerates from saved predictions without a fit?

## 2. Recipe, frozen before any fold ran

The repository's documented from-scratch CNN arm, unchanged: 64x64 grayscale, three conv blocks
16/32/64 with batch norm and max pool, global average pool, linear to four classes, Adam 1e-3,
batch 64, three epochs, unweighted cross-entropy, no pretraining, torch seed 1234, batch-order
seed 1000+fold, mean softmax within patient then argmax. Nothing is tuned and no configuration is
searched: a configuration chosen for producing a particular gap would be the defect this audit
exists to find.

## 3. Cohort and splits

The hash-verified Kaggle export, sha256 441c7790..., 1,322,017,985 bytes: 86,437 slices, 347
subjects, 1,417 series of 61 slices. The every-fourth-slice sample, 22,672 slices, supports 17,632
non-demented, 3,600 very mild, 1,312 mild and 128 moderate, over 266, 58, 21 and 2 subjects. Folds
are the repository's generator at seed 20261212 on the full manifest, drawn once over images and
once over subjects, so the only difference between the arms is the unit of the split.

## 4. The two commands

- **FIT** (`fit.py`): verifies the archive hash, prepares the manifest, folds and the 64x64 array,
  asserts the split invariants, then runs `code/run1_fit.py` once per arm and fold. It writes the
  per-fold out-of-fold predictions, the checkpoint, the fold's meta and a hash of everything SCORE
  will read. It is resumable and refuses to resume a directory prepared from a different archive or
  whose prepared arrays changed.
- **SCORE** (`score.py`): reads only the saved predictions and the prepared index, with no torch
  and no images, and regenerates the table. It refuses a run with a missing fold, a slice scored
  twice or not at all, a prediction file that does not match the recorded hash, or a prepared array
  that changed.

## 5. Assertions the run makes

No subject appears in both the training and evaluation side of any patient-grouped fold; no image
appears on both sides of any slice-random fold; exactly one out-of-fold prediction exists per
included slice per arm; the cohort and class supports are the declared ones; the two arms score the
same patients in the same order.

## 6. Statistic

Per arm: slice-level and patient-level accuracy, balanced accuracy and per-class recall; the pooled
out-of-fold patient confusion counts, so balanced accuracy comes from counts pooled across folds
rather than averaged across folds. The paired gap between the arms resamples the same patients in
both arms in each draw, 2,000 draws, seed 20261215, and is conditional on the fitted runs.

## 7. Decision rule

The four-cell table the submission reports is SCORE's output on the completed run. If any arm is
incomplete, no headline comparison is reported from it. If a fold's saved predictions do not
regenerate its own metrics under SCORE, the run is rejected rather than reported.

## 8. Where it runs

Per the reviewer's instruction the reported run is fitted on the authorised Kaggle GPU and the
table is regenerated from its saved predictions in a clean directory on this box. The CPU smoke
test in `research/cnn_fresh_20261215` proves the runner and stays out of the report; its fold-0
predictions in both arms hash identically to the retained 14 December arrays, which is recorded as
a runner check, not as a result.

## 9. Result

Ten fits, both arms, on this box: slice-random 0.8703 accuracy and 0.5140 balanced accuracy,
patient-grouped 0.6744 and 0.3312, gap +19.60 points of accuracy [14.12, 24.50] and +18.29 of
balanced accuracy [11.63, 24.49] on 347 paired patients. Per-class recall 0.9887 / 0.4483 / 0.6190
/ 0.0000 on the slice-random arm and 0.7556 / 0.5690 / 0.0000 / 0.0000 under grouping.

All ten saved out-of-fold probability arrays hash identically to the arrays the 14 December run
retained, so this is a clean full refit reproducing that run fold by fold, not only in the cells.

## Declared values

| value | declared | file |
| --- | --- | --- |
| `arms.random.patient_level.accuracy` | 0.8703 | `results/table.json` |
| `arms.random.patient_level.balanced_accuracy` | 0.5140 | `results/table.json` |
| `arms.grouped.patient_level.accuracy` | 0.6744 | `results/table.json` |
| `arms.grouped.patient_level.balanced_accuracy` | 0.3312 | `results/table.json` |
| `arms.random.patient_level.recall.non_demented` | 0.9887 | `results/table.json` |
| `arms.grouped.patient_level.recall.very_mild` | 0.5690 | `results/table.json` |
| `gap.slice_random_minus_patient_grouped.accuracy.mean` | 0.1960 | `results/table.json` |
| `gap.slice_random_minus_patient_grouped.balanced_accuracy.mean` | 0.1829 | `results/table.json` |
| `cohort.subjects` | 347 | `results/table.json` |
