# cnn_arm_rerun_20261214

## 1. Question

The six claim rows that quote the from-scratch CNN arm, C01, C02, C05, C06, C07 and N10, carry
numbers from a run whose outputs were never retained (`cnn_cancellation_2026-12-12`). Can the
documented method be run again with every input, parameter, prediction and fitted artefact kept,
so those numbers are backed by files a reviewer can open and recompute?

## 2. Population

The verified Kaggle export `ninadaithal/imagesoasis` version 1, sha256
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`, every fourth slice of each
61-slice series: 22,672 slices, 347 subjects, 1,417 series, four classes with subject support
266 / 58 / 21 / 2. The five folds are `experiments/01_four_cells/make_splits.py` at seed 20261212,
drawn on the full 86,437-row manifest, evaluated on the sample, under each arm's own fold column.

## 3. Recipe

The documented method for that arm (`experiments/02_accuracy_cancellation/README.md`,
`docs/withheld.md`): 64x64 grayscale, three convolutional blocks 16/32/64 with batch norm, ReLU and
max pool, global average pool, linear to four classes, Adam 1e-3, batch 64, unweighted
cross-entropy, no pretraining, mean of the per-slice softmax within subject then argmax, subject
level, subject bootstrap 2,000 draws at seed 20261212, exact McNemar. The four choices the record
leaves open are fixed here at the runbook's values and named as such in `config.json`: the fold
population drawn on the full manifest, torch seed 1234, mean-softmax aggregation, and a three-epoch
budget.

## 4. Statistic

Subject-level accuracy, balanced accuracy and per-class recall for both arms; the exact McNemar on
paired subject correctness, slice-random against patient-grouped; the two inflations, accuracy and
balanced accuracy, as the difference of the two arms.

## 5. Decision rule, fixed before the run

- The run is reproducible if, run again on this box, it lands on the 2026-12-13 probe's values and
  its per-fit probability arrays hash to the hashes that probe recorded. Then the shipped arrays
  are the artefact and the six rows are backed by this folder.
- It is not reproducible if the arrays or the cells differ. Then this folder reports what it
  produced, the difference is stated, and no published number is changed on its authority alone.
- Either way nothing here is a verdict on the original run: that run's configuration is unrecorded
  and cannot be re-run.

## 6. Values

Recorded after the run. See `results/run1_cells.json` and `results/run.log`.
