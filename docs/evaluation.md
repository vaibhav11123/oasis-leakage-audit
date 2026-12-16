# Evaluation: who was held out, and what one score means

This page answers the question a reviewer asks of every number in this repository: when a
result says 0.859, which people were held out, how many of them were there, and how many
times does one person count.

Line numbers are as of the reviewed snapshot `9c4f9ba`. Links are relative to the repository
root, and each one lands on the function or record that does the thing the sentence says.

## The cohort

The Kaggle OASIS-1 2D export: 86,437 slices over 347 subjects, in 1,417 series of 61 slices,
labelled with four CDR classes. The class support is lopsided in the way the clinical
population is: 21 subjects are mild and 2 are moderate, and the majority class carries 0.767
of the cohort at subject level and 0.778 at slice level, which are the two constant baselines
in `claims/claim_table.csv` (M02), with the priors themselves in N11. Both are quoted from the
research map the write-up was built from, not recomputed from anything in this tree, and they
read as quoted here rather than as measurements. No row carries the four counts as counts: the 21
and the 2 are the supports the paper's section 1 names, and N07 records the two-subject class as
"0 of 2".

A subject is an OASIS subject id, not a session and not a series. Where the export carries
`session`, `series` and `slice_index`, the slice key is those three joined, so a slice can be
traced back to the acquisition it came from; where it does not, the slice rows are identified
by subject and row order only. That difference matters for anyone recomputing a per-position
curve, and `docs/pages/task2-slice-position.md` is where it is worked through.

One denominator in the write-up is not this one. The nearest-neighbour result in section 1,
0.9565 at one neighbour, is computed over the embedding dump, which pins one series per
subject: 347 subjects times 61 slices, 21,167 slices. The export holds 86,437 slices over the
same 347 people, so the two populations are different and each claim row carries the
denominator it was computed on.

```mermaid
flowchart TD
  A[347 subjects, 86,437 slices] --> B{who is assigned first}
  B -->|slices, one at a time| C[slice-random: a fold holds slices of people who are also in training]
  B -->|people, before their slices| D[patient-grouped: a fold holds whole people]
  C --> E[fitting, inside the fold]
  D --> E
  E --> F[one score per slice]
  F --> G[slice metric: every slice counts]
  F --> H[mean of the per-slice probabilities within subject, then argmax]
  H --> I[person metric: every person counts once]
```

<a id="split-construction"></a>

## Split construction

Two splits, five folds, one seed, and only the assignment rule changes between them. Both are
realised by `experiments/01_four_cells/make_splits.py`; the seed is 20261212, and the same
seed set drives the models, the bootstrap and the paired test.

Under the slice-random split, slices are dealt to folds one at a time, so a person's own
slices land on both sides of a fold boundary: 347 of the 347 subjects have at least one slice
in their own fold's training set, which is every subject in the panel. Under the patient-grouped split, people are assigned first
and their slices follow, so the number is 0. The script computes both numbers and prints
them rather than asserting the zero, which is the difference between a construction and a
claim: `experiments/01_four_cells/run_spec.json` records the realised overlap in its
`fold_population` field, and the two numbers above are that record.

The two split arms also differ in class stratification / balancing. The accuracy and
balanced-accuracy gaps on the four-cell table (L01–L11) are between these two measured
protocols, not a pure isolation of patient overlap alone.

The split grid on the README's first screen is this construction drawn for six people, and
`docs/check-split.md` is the label-free check that produces the same verdict on someone
else's split, with no model and no training.

## What happens inside a fold

Stated plainly, because it is the part of this pipeline a reader cannot inspect here: the
four-cell table starts from exported predictions, not from images. The normalisation,
resampling and any projection were fitted inside the fold that used them, upstream of the
exports, and nothing in this repository refits a transform. So a reviewer who wants to check
fold-local fitting has to go to the export's own record, and this repository can show the
assignment, the metric and the aggregation but not the fitting.

What the repository does hold for that question is the construction record per experiment,
`experiments/<dir>/run_spec.json`, whose fields are the paper's own, and the one training run
it holds end to end, `experiments/11_official_mlp_rebuild/`, where the fold-local steps are
in code. Its README says before anything else that the rebuild is not a reproduction of the
published arm.

<a id="aggregation"></a>

## Aggregation: 61 slices, one person

A person's prediction is the mean of the per-slice class probabilities within the subject,
then argmax: `experiments/01_four_cells/aggregate_slices.py`, the block at lines 81 to 86,
which also writes the provenance record naming the rule. Mean-then-argmax is a choice and not
a law; no other aggregation was tested, and a reader who wants a different one can rerun that
script against the same slice rows without touching anything else.

The consequence is one row per subject per split, with `n_slices` beside it, so the number of
slices behind a person is visible in the file rather than implied.

## Worked example: the same slice scores, two metrics

Two real numbers first, because this is the whole point of the section. The same 86,437
slice scores, scored two ways on the leaky split, give 0.846 accuracy and 0.645 balanced
accuracy when every slice counts (claim rows L05 and L06) and 0.859 and 0.606 when every
person counts once (L01 and L02). Nothing changed but the unit of the denominator.

The arithmetic behind that, on invented probabilities rather than a subject from the cohort: no
artefact in this repository stands behind the numbers in this table and none can, because no
per-subject scores ship (claim row N92).

| slice | p(non-demented) | p(very mild) | p(mild) | p(moderate) | predicted |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.70 | 0.20 | 0.09 | 0.01 | non-demented |
| 2 | 0.40 | 0.45 | 0.14 | 0.01 | very mild |
| 3 | 0.35 | 0.40 | 0.24 | 0.01 | very mild |
| mean | 0.4833 | 0.3500 | 0.1567 | 0.0100 | non-demented |

The subject's true label is non-demented. Scored slice by slice, the subject contributes one
correct and two wrong slices, 0.333. Scored as a person, the mean probability is highest for
the true class and the subject contributes one correct prediction, 1.0. Two of the three
slices were wrong and the person is still right, which is why the person metric is not simply
the slice metric with a coarser denominator.

Balanced accuracy then reads the class mix differently at each unit. At slice level a class
with many slices contributes many terms to its own recall; at person level each class
contributes one term per person and every class weighs the same. With the class support above,
that difference is most of the distance between 0.645 and 0.606 on the leaky split, and
between 0.306 and 0.277 on the grouped one (L06 and L08 against L02 and L04).

## Metrics, and the unit they resample

All four are in `experiments/01_four_cells/metrics.py` and stated in `docs/input-schema.md`.

| metric | function | what it does here |
| --- | --- | --- |
| accuracy | `metrics.py:28` | the prior-weighted sum of per-class recall, which is why one class can pay for the others |
| balanced accuracy | `metrics.py:32` | the mean of per-class recall over all four classes, so a class with no correct prediction enters at 0 rather than being dropped |
| macro F1 | `metrics.py:40` | a never-predicted class stays at F1 = 0 |
| AUC | `metrics.py:51` | macro one-vs-rest, ties counted half |

Intervals resample subjects, never slices: 2,000 draws, seed 20261212, `metrics.py:92` for a
cell and `metrics.py:167` for the same thing computed from a confusion tensor. Slice-level
rows resample subjects too and pool a resampled subject's slices, so their intervals are
clustered rather than naive, which is the only defensible reading of a denominator whose rows
are not independent. Slice-level AUC is a point estimate with no interval claim: a clustered
interval needs a ranking recomputation per resample, and the claim table does not make that
claim.

The paired comparison is an exact McNemar on subject-level correctness, `metrics.py:110`,
which is what makes 36 against 0 the strongest sentence in the table: the leak adds 36
subjects and loses none, so the two splits do not trade errors.

## Outputs

`make` regenerates these and they are not committed, because a result checked in can drift
from the code that produced it:

| file | what it is |
| --- | --- |
| `table1_four_cells.csv` | one row per (model, split, level): n, four metrics, each with a subject-bootstrap interval |
| `table1_four_cells.md` | the same as a markdown table |
| `table1_mcnemar.csv` | paired subject-level correctness between the two splits, exact binomial p |
| `fig1_inflation_by_metric.png` / `.pdf` | inflation by metric per model, with paired intervals |

What the numbers should look like on the real export is in `claims/claim_table.csv`, rows
L01 to L11 and C01 to C07. `python3 experiments/01_four_cells/reproduce.py --check-claims`
compares the two and exits non-zero on any mismatch beyond `--tol`, which defaults to 5e-4;
the comparison itself is `reproduce.py:34`.

## Where this page's own claims are

The cohort counts are rows of their own: N02 for the gallery and its 21,167 slices, N06 for
the 86,437 slice rows per partition, N11 for the class priors, M02 for the two constant
baselines, and N03 to N05 for the nearest-neighbour rates. The four cells are L01 to L08; the
two inflations are L10 and L11; the paired test is L09, and the CNN's four cells are C01 to
C07. The figure on the README's first screen reads L01 to L11 and asserts them before it
draws, so a stale cell fails the build rather than shipping.
