# What is in this directory, and what is deliberately not

This repository ships code, split logic, aggregate results and provenance. It does
not ship images, subject identifiers, per-subject predictions or the clinical table.

Two reasons, and the second one is the binding one:

1. **Subject-level data is not ours to publish.** OASIS-1 is released under a data
   use agreement: non-commercial academic use, access by request, acknowledgement and
   citation of Marcus et al. 2007, *Journal of Cognitive
   Neuroscience* 19(9):1498-1507, and redistribution only under the same terms. The
   Kaggle upload's Apache-2.0 label does not override that, because the images in it are
   OASIS-1 data; `CREDITS.md` has the terms in full. A per-subject predictions file is a row per person with their
   diagnosis on it, which is the thing the agreement is about.
2. **The numbers in `claims/claim_table.csv` are ours, and they should be checkable
   without the rows.** So every claim carries its cohort, denominator, interval and
   the run that produced it, and the pipeline below regenerates the table from the
   predictions the moment you have them.

## The one input the pipeline needs

`predictions/subject_predictions.csv (under the data root, not in this tree)`, one row per subject per model per split.
Put it here (or pass `--predictions`), then run `make`.

| column | type | meaning |
| --- | --- | --- |
| `subject_id` | string | pseudonymous subject key; must be stable across splits |
| `model` | string | `linear-16x16` or `cnn-from-scratch` (any label works) |
| `split` | string | exactly `slice_random` or `patient_grouped` |
| `fold` | int | outer fold the row was predicted out of |
| `y_true` | string | one of `non_demented`, `very_mild`, `mild`, `moderate` |
| `y_pred` | string | aggregated subject-level decision |
| `p_non_demented` ... `p_moderate` | float | aggregated class probabilities, rows sum to 1 |

Constraints the loader enforces: exactly one row per `(subject_id, model, split)`,
the four probability columns present, and no split label other than the two above.
Slices are aggregated to subjects *before* this file is written, so nothing
downstream can accidentally resample slices.

### How the aggregation was done, and why it is a choice

Slice probabilities are averaged within subject, then argmax at 0.5. Mean-of-softmax
is used because the assumption behind it is stated and falsifiable: severity is
diffuse through the brain rather than localised. Top-5 mean, max and majority vote
were carried as sensitivity arms and move calibration more than ranking (patient-level
AUC 0.905 / 0.904 / 0.906 under three rules on 1,457 patients, from the literature,
not from this cohort). Any number in this repository is a mean-of-softmax number.

## One column that looks like a mismatch and is not

The subject-score export carries `n_slices_linear`, which sums to 432,185 over 347
subjects, about five times the export's 86,437 slices. It is not a larger slice
population: in the delivered slice export the count is exactly 5.00 times the slice
count for every one of the 347 subjects (minimum, median and maximum all 5.00), which
is the five-fold out-of-fold scoring pass counting each slice once per fold. The
86,437-slice, 1,417-series denominators in the write-up are the ones to quote; the
column is a slice-fold count.

## Reproducing the inputs you do not have

The slice-level export used here is the Kaggle OASIS-1 2D slice set
(`kaggle.com/datasets/ninadaithal/imagesoasis`): 86,437 slices, 1,417 series of
61 slices, 347 subjects, classes 67,222 / 13,725 / 5,002 / 488 at slice level and
266 / 58 / 21 / 2 at subject level. The split is patient-grouped on the four-digit
subject identifier taken from the filename `OAS1_dddd_MRd_mpr-d_ddd.jpg`.

A group-disjoint split is only checkable if the split is a file, so the generator
lives in `scripts/make_splits.py` with its seed and the realised overlap printed
beside it: zero for the grouped arms, and the naive arm's overlap reported rather
than removed, because that overlap is the object of measurement.
