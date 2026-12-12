# Runbook: the two rebuilt arms

Run folder built 2026-12-12 on one CPU (1 vCPU, no GPU), Python 3.10.12, torch 2.14.1+cpu,
numpy 2.2.6, pandas 2.3.3, Pillow 12.3.0, scipy 1.15.3.

## What this folder is

Two runs that the paper quotes were rebuilt from public data, and the CNN arm was then
swept over the construction choices its own record never fixed. Nothing was tuned to a
published number. Every cell of every run is in `results/`, and every fit's per-slice
probabilities are in `predictions/slices/`.

## Input

`ninadaithal/imagesoasis` version 1, fetched from the public Kaggle download endpoint
(no account needed): **1,322,017,985 bytes**, sha256
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`, byte-identical to
the hash in the brief. Verified contents: 86,437 JPEGs, 347 subjects, 1,417 series of 61
slices, slice-level 67,222 / 13,725 / 5,002 / 488, subjects 266 / 58 / 21 / 2. The zip is
not in this folder; `inputs.sha256` records the hash and `regenerate.sh` refuses any other
file.

## Run one: the CNN arms

Recipe, from what the repository documents and nothing else
(`experiments/02_accuracy_cancellation/README.md`, `docs/withheld.md`, and the frozen
`experiments/09_exposure_control/FROZEN.md`, which calls the same recipe "the audit's
rebuild spec"): 64x64 grayscale, Conv 16/32/64 with batch norm, ReLU and max pool, global
average pooling, linear to 4 classes, Adam 1e-3, batch 64, 3 epochs, unweighted
cross-entropy, no pretraining, torch seed 1234, batch order seed 1000+fold, every fourth
slice per series (22,672 images, the documented count), folds from the repository's own
`make_splits.py` at seed 20261212 (patient-grouped overlap 0 subjects, naive overlap 347),
mean-of-softmax aggregation, and the repository's `metrics.py` for cells (2,000-draw
subject bootstrap, seed 20261212) and exact McNemar.

Result (subject level, 347 subjects): slice-random 0.870 [0.836, 0.905] accuracy and 0.514
[0.454, 0.724] balanced accuracy; patient-grouped 0.674 [0.625, 0.723] and 0.331 [0.297,
0.462]; McNemar 84 vs 16, p = 2.6e-12; inflation +19.6 points accuracy and +18.3 balanced
accuracy. The published cells are 0.772 / 0.567, 0.775 / 0.285, 49 vs 50 at p = 1.0, and
-0.3 / +28.2 points.

The per-slice export is `predictions/run1_slice_predictions.csv.gz`: 45,344 rows = 22,672
slices x 2 splits, columns `split, subject, session, series, slice_index, path, true_label,
pred_label, p_non_demented, p_very_mild, p_mild, p_moderate`.

## Run two: the matched-exposure control

The delivered `experiments/09_exposure_control` code, unmodified, against the same zip.
Its own `prep.py` and `build_folds.py` reproduce the frozen design exactly before any fit:
21,622 sampled images from 366 sessions, folds seed 2026, panel 70/70/69/69/69, evaluation
panel 4,251 images, arm A 17,298 training images, arm B 17,098-17,298 with the recorded
per-class shortfalls. 30 fits: 5 folds x 2 arms x 3 seeds, torch seed 1234+7777*seed,
batch order 1000+fold+333*seed.

It reproduces E01-E04: seed-averaged accuracy +0.0041 [-0.0173, +0.0259], balanced
accuracy +0.0560 [+0.0298, +0.0876]; on the ten same-basin fold-seed pairs balanced
accuracy +0.0747 with t95 [-0.0215, +0.1709] and accuracy +0.0115 [-0.0211, +0.0440];
paired difference +0.0633 [-0.0321, +0.1586]; per-class direction agreement Pearson r
0.814; 25 of 30 fits collapsing to Non Demented; 10 of 15 fold-seed pairs agreeing on the
collapsed class. The delivered `analyze.py`, `analyze3.py` and `eval_preds.py` read
unseeded filenames and fail on the 30-fit seeded runner's output, so `code/run2_score.py`
scores the seeded predictions and adds the same-basin accounting that no delivered script
computes. Run-two per-subject predictions are in `predictions/run2/`.

## The sweep of the unrecorded choices

`SWEEP.md` is the declaration, written before the fits it governs. Five factors, all
reported in `results/all_combinations.csv` (51 rows: 17 combinations x 3 aggregations):
epochs {1,2,3,5}, capacity {16-32-64, 32-64-128, 16-32-64-128}, seeds {1234, 20261212, 7,
4242, 9001}, naive-fold population {full 86,437, sample 22,672}, aggregation {mean softmax,
majority vote, mean logits}; level is subject (primary, the paper's) with slice cells as a
secondary readout. 165 fits in total, all on one CPU.

Two statements belong in the construction record, not in a verdict:

* No combination reproduces the published pair of accuracy cells. Accuracy inflation is
  positive in every one of the 51 rows, from +3.2 to +48.7 points, against a published
  -0.3. The grouped arm's accuracy never reaches the published 0.775: across every
  combination it runs 0.432 to 0.723.
* The balanced-accuracy inflation does reach the published value at one construction:
  capacity 16-32-64-128 with mean-softmax aggregation gives +28.6 points against the
  published +28.2, and a slice-random balanced accuracy of 0.595, inside the published
  interval [0.515, 0.793]. Its accuracy inflation in that same construction is +45.0
  points.

Three near-misses are worth naming because they are single cells, not pairs: slice-random
accuracy 0.772 exactly at 2 epochs with majority vote; balanced-accuracy inflation +28.6
at four blocks; accuracy inflation +3.2 points at 2 epochs with mean logits. No
construction lands on more than one of them at once.

What remains unrecorded and cannot be recovered from the delivered material: the CNN
arm's own code, its torch seed, which manifest its naive folds were drawn on, its
convolutional widths, its epoch count, and whether its reported cells came from the same
fits as its McNemar. The sweep prices those choices rather than closing them.

## Layout

    code/            every script that ran, plus make_splits.py and metrics.py copied
                     verbatim from the repository (sha256 in inputs.sha256)
    manifest/        images.csv (86,437 rows), sample.csv (22,672 rows), both fold files
    predictions/     run1_slice_predictions.csv.gz, run1_subject_predictions.csv,
                     run2/ (30 per-subject files), slices/ (every fit's per-slice probs,
                     float16, with manifest.csv)
    results/         every table: run1_cells, run1_comparison, run2_cells,
                     run2_comparison, budget_probe, capacity_probe, seed_sweep,
                     all_combinations.{csv,md,json}
    work/            derived arrays and checkpoints; not shipped, rebuilt by
                     regenerate.sh
    regenerate.sh    rebuilds the arrays and every table from the zip and the exports

## Regenerating

    OASIS_ZIP=/path/to/imagesoasis.zip ./regenerate.sh /tmp/regen-oasis

Checks the input hash, decodes the 22,672-slice sample, rebuilds both splits, restores the
per-slice exports, re-scores every table and diffs the result against the shipped
`results/all_combinations.csv`. `REFIT=1` additionally re-runs the fits (~4 h).
