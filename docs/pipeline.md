*This is the write-up agent's own README, as delivered, and it describes the
`scripts/` layout it shipped with. In this repository those files live together in
`experiments/01_four_cells/`, and the claim table sits at `claims/claim_table.csv`; the tree at the top
of `README.md` is the current one.*

# OASIS-1 slice leakage: does a metric still show it when a CNN does not?

One command reproduces Table 1 and Figure 1:

```
make
```

Three inputs, all documented in `data/README.md` and none of them shipped:
a subject-level predictions file, a slice-level predictions file, and the same
subject-level file aggregated from the slices (`scripts/aggregate_slices.py`). Or
point it at your own:

```
python3 scripts/reproduce.py --predictions a.csv --predictions b.csv --slices c.csv
```

Output: `results/table1_four_cells.csv`, `results/table1_mcnemar.csv`,
`results/fig1_inflation_by_metric.png`, and a provenance record per result.

## The claim this repository reproduces

On the Kaggle OASIS-1 2D slice export, a from-scratch CNN shows **no accuracy
inflation at all** between a slice-random and a patient-grouped split (-0.3 points,
McNemar 49 against 50, p = 1.0) while showing **28.2 points of balanced-accuracy
inflation on the same folds**. A linear model on the same export shows 10.4 points
of accuracy inflation and 32.9 of balanced accuracy, McNemar 36 against 0.

So whether a leaky benchmark looks inflated depends on the metric *and* on the
model, and accuracy is the reading most likely to go blind. Table 1 is the four
cells behind that; Figure 1 is the same thing as a picture, with paired intervals.

Every number in the write-up has a row in `claim_table.csv`, with its cohort,
denominator, interval and source, and every row says what stands behind it:
`regenerated` (a delivered file reproduces it, 99 rows), `quoted` (a run that is not in
this repository, 53), `derived` (arithmetic over other rows, 9), `cohort` (7), `summary`
(2), `scope` (2), `citation` (8) or `unsupported` (1). For two arms the delivered file is a run package held
outside the repository rather than an output checked into it: the official-release rebuild
in `experiments/11_official_mlp_rebuild/` and the pre-registered magnitude test in
`experiments/12_routeA_predictive/`. Both packages carry the recipe and the hashes of the
files that cannot ship under the data use agreement, and each directory's README says what
a reader has to restore to re-run it.
`scripts/check_coverage.py` fails if a number in the write-up appears in no row, and
`scripts/check_figure_coverage.py` holds every committed canvas to the same rule through its
text layer.

## The construction record

Every experiment directory carries `run_spec.json`: input and its hash, sampling rule, split
construction and seed, fold population, model and init seed, training budget, aggregation
rule, evaluation level, metric definitions, bootstrap seed, and the artefact that carries the
numbers. The field list is the one the paper's construction record names, so the two can be
read side by side.

A field either carries a value or says `unrecorded` with a note naming what the
reconstruction found. The second form is not a gap left open by accident: it is the honest
state of an arm whose original construction is not documented, and it is what the CNN arm
says about the choices under review. `scripts/check_run_specs.py` runs inside `make check`
and fails on a directory with no spec, a field that is missing, or a field that is empty,
so the gap cannot reappear quietly.

One deviation is on record because it is an environment fact rather than a construction
choice. The starter notebook that came with the assignment names `/kaggle/input/imagesoasis`
for the dataset, and Kaggle's current mount layout puts it at
`/kaggle/input/datasets/ninadaithal/imagesoasis` instead. The comparability run carries one
added cell between her first and second cells that resets `DATA_ROOT` to the real mount,
commented as environment only. Her five cells are byte-identical and no configuration
parameter changed.

The comparability run's artefact records only its final aggregation. `results.json` holds three
keys, `image_level`, `subject_grouped` and `inflation`, and each arm carries `arm`, `n_train`,
`n_val`, `n_test`, `accuracy`, `balanced_accuracy`, `recall_by_class` and `n_subjects`. It records
no fold membership, no decoded or normalised tensors, no initial weights or batch order, no first
loss and update, and no saved logits. A reconstruction therefore cannot be diverged from it step
by step: the earliest step the artefact records is the last one, subject aggregation. Divergence
would need a notebook that saves those intermediates, which would not be the notebook that ships,
so that comparison is closed as unachievable rather than left open.

One pass at reading that artefact ran in the notebook's own console, and it is recorded here for
two reasons. The editor reported a draft auto-save error while the session was open:
`ConcurrencyViolation Sequence number must match Draft record: KernelId=..., ExpectedSequence=39,
ActualSequence=37, AuthorUserId=...`, followed by `The above error occurred while auto-saving
draft` (the account identifiers are redacted here and stand in full in the run note). No cell was
executed and no cell output changed, and the notebook shows no saved version, but a draft auto-save
is a write to the account and it errored, which is why no further pass was taken. The support count
the pass was for returned nothing, because the dataset path yielded no image files in the console
kernel.

One check is recorded here because it caught something rather than because it passed. The first
clean-checkout pass over the vote trace probe found that two 65-swap contrasts and the arm-identity
line had been added to the committed output by a separate patch instead of being computed by
`run.py`, so a fresh clone reproduced the run but not the whole file. They are computed in the run
now, and the second pass comes out byte-identical to the committed output, aggregate and private
trace both. The check is a `git clone` into an empty directory, the probe run there, and a diff
against what the repository carries.

## What is not here, and why

- **No images, no subject identifiers, no per-subject predictions.** OASIS-1 is
  under a data use agreement (non-commercial academic use, access by request, redistribution
  only under the same terms). The Kaggle upload's Apache-2.0 label does not override it. See
  `data/README.md`.
- **No retraining of the CNN.** This repository starts from exported predictions. It does
  not train a CNN and cannot: that needs the images and the GPU budget. The one training
  run it does hold is `11_official_mlp_rebuild`, which rebuilds the official-release MLP
  from the twelve discs; that run's README says plainly that the rebuild is not a
  reproduction of the published arm.
- **No ds004856 replication data.** The Dallas Lifespan Brain Study numbers in the
  write-up come from a separate cohort and a separate run, and no per-subject scores from
  it are shipped. Those rows are marked `quoted` in the claim table.
- **No donor-arm or matched-pair numbers that regenerate.** Both are reported in the
  write-up from the earlier run: the donor arm's balanced accuracy is 0.500 because the
  arm collapses onto one class, and the matched-pair disagreement was three cohorts
  rather than one cohort measured three ways. Neither can be recomputed from the
  delivered exports, and `claims/withheld.md` says what that costs.

Consequence, stated plainly: `make` on a checkout of this repository will stop and
tell you the predictions file is missing. That is the designed behaviour, not a
broken build. The unit tests run without any data: `make test`.

## What reproduces today

Against the exports this project holds, all 99 rows marked `regenerated`
reproduce: every cell the linear model contributes at both levels and both splits, the
CNN's grouped cells, the two held-out graded models, the McNemar of 36 against 0, both
inflation figures (10.4 points of accuracy, 32.9 of balanced accuracy), the export's own
row counts, per-class recalls and bootstrap seed, the rebuilt official-release cells
(O06-O12) from the run package in `11_official_mlp_rebuild`, and the magnitude test's
readings (F01-F09) from the package in `12_routeA_predictive`, the smoothing readings
(V07-V09) from the run in `15_routeA_smoothing`, the 51-construction sweep (C08-C12) from
`16_cnn_reconstruction_sweep`, and the whole Dallas
cohort (D02-D12, D14-D18, D20, D21) from the run in `13_dallas_rerun`. The 53 `quoted` rows are
not re-derivable here, and the 9 `derived` rows are arithmetic over rows of either kind.

The two that do not are the CNN's slice-random cells: that arm was run earlier and its
per-slice predictions were not retained, so no delivered file carries the CNN scored under
the image-level split and those cells are permanently quoted rather than pending. The figure draws the linear panel
and names the omission on the canvas instead of leaving a blank. `claims/check_on_delivered_export.md`
is the row-by-row record.

## What the pipeline does

```
scripts/adapt_predictions.py   wide subject-score export -> the canonical long CSV
scripts/aggregate_slices.py    slice predictions -> subject predictions, mean softmax then argmax
scripts/selftest.py            arithmetic on hand-computed rows, no data needed
scripts/make_splits.py         both splits from an image manifest, prints realised overlap
scripts/metrics.py             accuracy, balanced accuracy, macro F1, macro AUC, bootstrap, McNemar
scripts/make_main_table.py     Table 1: four cells plus intervals, paired McNemar
scripts/make_main_figure.py    Figure 1: paired inflation by metric, per model
scripts/record_provenance.py   command, seed, input hashes, script version per result
scripts/reproduce.py           all of the above in order, with a claim check
scripts/check_coverage.py      every number in the write-up has a row in the claim table
scripts/check_figure_coverage.py  every number printed on a committed canvas has one too
scripts/check_stated_counts.py   a stated row or probe count matches the table and the tree
```

Conventions that change numbers, all enforced in `scripts/metrics.py`:

- Intervals resample **subjects**, never slices. 249 slices of one person are not
  249 independent observations; that is the assumption the audit prices.
- Balanced accuracy averages per-class recall over all four classes, so the
  two-subject Moderate class enters at recall 0 rather than being dropped.
- Macro F1 keeps a never-predicted class at F1 = 0. Dropping it turns a collapsed
  four-class model into a good one, which is a mistake this project made once.
- AUC is macro one-vs-rest with ties counted half. The first pass counted ties as
  zero; the difference is small and is reported rather than hidden.

## Reading the table

| cell | what it is |
| --- | --- |
| `slice_random` | the naive default: slices dealt to folds at random, so a person appears on both sides |
| `patient_grouped` | no slice of a test subject in training, from any acquisition |
| image level | one prediction per slice |
| subject level | slice probabilities averaged within subject, argmax at 0.5 |

The gap between the first two rows is the leakage. On this export it is 10.4 points
of accuracy and 32.9 of balanced accuracy for the linear model, and -0.3 and 28.2
for the CNN.

## Tree

This is the original pipeline's layout, as it was delivered. The layout of the repository
that actually ships is in the root `README.md`; the two differ in where the provenance
records live, and in one results directory being committed. Where they differ,
the root README is the one to read.

```
README.md                  this file
data/README.md             input schema, what is excluded, how the splits are built
claims/claim_table.csv     253 rows: cohort, outcome, denominator, estimate, interval, source, source kind
claims/withheld.md         what is contested or withdrawn, and why it is not reported
provenance/*.json          one record per result: command, seed, input hashes, script version
scripts/                   pipeline (see above)
results/                   outputs, not committed, with one exception:
                           experiments/16_cnn_reconstruction_sweep/results/ is committed,
                           because the paper says the sweep ships here and C08-C12 cite it
```

## Environment

Python 3.10, `numpy`, `pandas`, `matplotlib` only. The versions the results were
produced with are in `requirements.txt`. Runtime for Table 1 and Figure 1 on 347
subjects: about 20 seconds, almost all of it the 2,000-draw bootstrap.

## Known issues

- The CNN's slice-random decision thresholds were fitted on out-of-fold predictions
  from the same subjects they are then scored on, so that arm's sensitivity at fixed
  specificity is contaminated twice. The argmax metrics and the McNemar are not
  affected, and no sensitivity figure is quoted from that arm.
- The four-class restricted-cohort numbers are structurally broken: both Moderate
  subjects fall in two of five folds and the other three contain no Moderate slice
  in training. Three-class is the publishable restriction.
- `lambda`, the fraction of a metric's headroom a leak captures, is not
  cohort-invariant (0.203 full, 0.312 restricted). The relation is claimed within a
  fixed cohort only.
- The identity result is measured on 20 people aged 19 to 34, all non-demented: an
  existence proof in the easiest population, not a population estimate. The caveat
  travels with the number everywhere it appears.

## Data statement and licence

Code: MIT (`LICENSE`). Data: not included here, and not ours to licence; the OASIS-1
agreement allows redistribution only under its own terms. If you use the dataset, cite
Marcus et al. 2007, *Journal of Cognitive Neuroscience* 19(9):1498-1507,
doi 10.1162/jocn.2007.19.9.1498, and carry the OASIS acknowledgement with its grant numbers.
`CREDITS.md` gives the citation and the terms for every external input.
## Delivered paths that this file still names

Some paths in the delivered text were written before this tree's layout existed. They are kept as
they were written, and their current homes are:

| delivered path | where it lives now |
| --- | --- |
| `claims/SPEC_provenance.md` | `docs/spec-provenance.md` |
| `claims/check_on_delivered_export.md` | `docs/claim-check.md` |
| `claims/withheld.md` | `docs/withheld.md` |
| `data/README.md` | `docs/input-schema.md` |
