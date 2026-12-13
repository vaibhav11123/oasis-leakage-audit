# 01 Four cells: the leakage gap, two models, two splits

**Paper:** Table 1 (four rows, both metrics, the McNemar column) and Figure 1. Section 1
and section 2. **Claim rows:** L01-L11, C01-C07, N06-N09, N34.

Nine files here, exactly as delivered. This pipeline has no package layout and its
modules import each other by bare name (`import metrics as M` after putting their own
directory on `sys.path`), so they stay together in one directory rather than being split
into a package. The tenth file of the set, `check_coverage.py`, sits at `scripts/` in the
repository root, where the tree's shape puts it; it is the same file.

## Scripts

| script | what it produces | paper name |
| --- | --- | --- |
| `make_main_table.py` | one row per (model, split, level): n, accuracy, balanced accuracy, macro F1, macro AUC, each with a subject-bootstrap interval, plus the paired McNemar between the two splits | Table 1 and its McNemar column (L01-L08, C01-C04, L09, C05) |
| `make_main_figure.py` | inflation by metric for each model, with paired intervals, and the CNN's slice-random cells marked on the canvas as not regenerable | Figure 1 (L10, L11, C06, C07) |
| `reproduce.py` | the pipeline in order, with the claim check against `claims/claim_table.csv` | the gate a reader should use |
| `selftest.py` | arithmetic on hand-computed rows, no data needed | none |
| `metrics.py` | accuracy, balanced accuracy, macro F1, macro AUC, subject bootstrap, exact McNemar | every number above |
| `aggregate_slices.py` | slice predictions to subject predictions: mean softmax within subject, then argmax at 0.5 | the subject-level rows |
| `adapt_predictions.py` | the wide subject-score export to the canonical long CSV | the input format |
| `make_splits.py` | both splits from an image manifest, printing the realised overlap | the folds |
| `record_provenance.py` | command, seed, input hashes, script version per result | `runs/provenance/` |

## Inputs

Three files under the data root, none of them shipped:

- `predictions/subject_predictions.csv`, one row per subject per model per split, with
  the four class probabilities and the aggregated decision. Schema in
  `docs/input-schema.md`.
- `predictions/subject_from_slices.csv`, the same file rebuilt from the slice export,
  used as the aggregation check.
- `predictions/slice_predictions.csv`, the slice-level export, one row per
  slice-partition, 86,437 rows per partition.

`make table` and `make figure` stop with a message naming the missing file. That is
the designed behaviour. `make test` runs without any data.

## Conventions that change numbers

Intervals resample subjects, never slices. Balanced accuracy averages per-class recall
over all four classes, so the two-subject Moderate class enters at recall 0. Macro F1
keeps a never-predicted class at 0. AUC is macro one-vs-rest with ties counted half.
All four are enforced in `experiments/01_four_cells/metrics.py`.

## Seeds

Bootstrap seed 20261212, 2,000 draws, resampling subjects. McNemar is exact binomial,
no resampling. The split generator's seed is a `make_splits.py` argument and is
printed with the realised overlap.

## What cannot be regenerated

C01 and C02, the CNN's slice-random cells, and the minus 0.3 and 28.2 points that
follow from them (C06, C07). That arm was run earlier and its per-slice predictions
were not retained, so no delivered file carries the CNN scored under the image-level
split. `reproduce.py` reports them as NOT COMPUTABLE and `make_main_figure.py` names
the omission on the figure instead of leaving a blank. See `docs/claim-check.md` for
the row-by-row record.
