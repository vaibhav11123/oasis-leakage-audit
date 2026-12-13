# Probe: cnn_rerun_20261213

## 1. Question

Run the from-scratch CNN arm of the four-cell table on the documented rebuild recipe, and ask of
each of the six claim rows that quote it (C01, C02, C05, C06, C07, N10): does a fresh run land on
the row's published value, yes or no?

## 2. Eligible population

The Kaggle OASIS-1 2D slice export, `ninadaithal/imagesoasis` version 1: 86,437 slices, 347
subjects, 1,417 series of 61, four CDR classes (67,222 / 13,725 / 5,002 / 488 slices; 266 / 58 /
21 / 2 subjects). Input sha256 441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0,
1,322,017,985 bytes, fetched anonymously from the public Kaggle download endpoint.

Training and scoring use every fourth slice of each series (22,672 slices), which is the sample
the rebuild documented. Folds are the repository's own `make_splits.py` at seed 20261212, drawn on
the full 86,437-row manifest: patient-grouped overlap 0 subjects, slice-random overlap 347.
Nothing is selected after the fit: all 347 subjects are scored in both arms.

## 3. Statistic

64x64 grayscale, /255 float32, batch 64. Conv(1->16, 3x3, pad 1) + BN + ReLU + MaxPool2, then
Conv(16->32), then Conv(32->64), global average pool, Linear(64->4). Adam 1e-3, unweighted
cross-entropy, no pretraining, 3 epochs, torch seed 1234, batch-order seed 1000+fold.

Slice probabilities are averaged within subject (mean softmax), then argmax: one prediction per
person. Accuracy and balanced accuracy are the repository's `metrics.py` over 347 subjects, with
2,000-draw subject bootstrap intervals at seed 20261212 and exact McNemar on the paired
correctness of the two splits. Inflation is the slice-random cell minus the patient-grouped cell.
N10's per-class recall is computed on the slice-random arm at subject level.

## 4. Decision rule

For each row, fixed before the numbers were read: report the row's original value, the rerun value
and the difference. A row counts as reproduced only if the rerun equals the row's value at the
precision the row prints it (three decimals for the cells, exact integers for the McNemar counts,
one decimal for the inflation in points). Anything else is reported as not reproduced, with no
adjustment of the fit and no selection among seeds.

## 5. What would falsify it

A rerun cell landing on the row's printed value would falsify "the row cannot be reproduced", and
it would then be reported as a reproduction of that row. A rerun that differs from the tree's own
rebuild (0.8703 / 0.5140, grouped 0.6744 / 0.3312, McNemar 84 vs 16) while both differ from the
row would falsify the reading that the disagreement is about the original run alone, and would
point at the rebuild rather than at the row.

## 6. Declared values

| value | declared | file |
| --- | --- | --- |
| slice-random accuracy, subject level | 0.8588 | results/rerun_cells.json |
| slice-random balanced accuracy | 0.4892 | results/rerun_cells.json |
| patient-grouped accuracy | 0.6311 | results/rerun_cells.json |
| patient-grouped balanced accuracy | 0.3272 | results/rerun_cells.json |
| McNemar slice-random only right | 105 | results/rerun_cells.json |
| McNemar patient-grouped only right | 26 | results/rerun_cells.json |
| McNemar exact p | 1.88e-12 | results/rerun_cells.json |
| accuracy inflation, points | 22.77 | results/rerun_cells.json |
| balanced-accuracy inflation, points | 16.20 | results/rerun_cells.json |
| C01 rerun | 0.8588 | results/rerun_cells.json |
| C01 difference from the row's 0.772 | +0.0868 | patches/claim_rows.json |
| C02 difference from the row's 0.567 | -0.0778 | patches/claim_rows.json |
| C05 rerun counts | 105 vs 26 | results/rerun_cells.json |
| C06 difference from the row's -0.3 points | +23.07 | patches/claim_rows.json |
| C07 difference from the row's +28.2 points | -12.00 | patches/claim_rows.json |
| N10 recall non_demented | 0.9887 | results/rerun_cells.json |
| N10 recall very_mild | 0.3966 | results/rerun_cells.json |
| N10 recall mild | 0.5714 | results/rerun_cells.json |
| N10 recall moderate | 0.0000 | results/rerun_cells.json |
| N10 difference on very_mild from 0.603 | -0.2064 | patches/claim_rows.json |

## Notes

What this run can claim: on this recipe, this data and this box, the six rows' values do not
reproduce, and the disagreement is not a matter of one cell. What it cannot claim: that the
published values were wrong, or that this run is the original run. The original arm's code, seed,
widths, epoch count and fold population were never recorded (C01, C13), so no rerun can be the
original; the 51-construction sweep in `experiments/16_cnn_reconstruction_sweep/` priced those
choices and never landed on the published pair either.

It also cannot claim to reproduce the tree's own rebuild. Every cell differs from
`experiments/16_cnn_reconstruction_sweep/results/run1_cells.json`: 0.8588 against 0.8703,
0.4892 against 0.5140, 0.6311 against 0.6744, 0.3272 against 0.3312, McNemar 105 vs 26 against
84 vs 16. The recipe, seeds, folds, sample, decode and library versions are the same (torch
2.14.1+cpu, numpy 2.2.6, Pillow 12.3.0, Python 3.10.12; the decode prints the runbook's own
mean 41.86 std 42.05), so the difference is not a documented parameter. What is measured here: this box is deterministic run to run. The same fit (patient-grouped fold 2) was
run twice more from an empty state, and both repeats are byte-identical to the shipped fit: max absolute
difference 0.0, per-slice probability sha256 8da84b0186ee1d5a in all three, identical predicted counts.
So the disagreement is between machines, not run-to-run noise on this one.

The spec was written after the fits, so `spec_status` is `reconstructed-after-run`. The recipe
itself was fixed before the run by the tree's own documents, not by this file.
