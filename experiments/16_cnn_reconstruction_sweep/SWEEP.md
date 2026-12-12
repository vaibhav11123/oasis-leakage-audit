# Declared sweep of the four unrecorded choices in the CNN arm

Written 2026-12-12 07:29 IST, before any sweep fit was run, and before the first
result of the sweep was seen. Everything below is fixed. No choice in it was
revised after a cell came in.

## Why this file exists

The CNN arm's four cells (C01-C04), its McNemar (C05) and the two inflations (C06,
C07) come from a run whose code was never delivered. The rebuild at the declared
recipe (population `full`, seed 1234, aggregation `mean_softmax`, level `subject`)
came out at 0.870 / 0.514 / 0.674 / 0.331 with McNemar 84 vs 16. That does not
reproduce the published 0.772 / 0.567 / 0.775 / 0.285, 49 vs 50.

Four choices in the original arm were never recorded. This file declares a sweep of
all four, run once each, with every cell of every combination reported.

## Choice 3, the evaluation level, is settled from the record and is not swept as a question

The published cells are **subject level**. Three independent statements in the
delivered material say so, and none says otherwise:

- `docs/paper.md`, Table 1 header: "Subject level, 347 subjects, four CDR classes".
- `claim_table.csv`, rows C01-C04: `cohort` = "Kaggle 2D slice export: 86,437 slices,
  347 subjects, four CDR classes"; `denominator` = "347 subjects"; `level` = `subject`.
- `docs/paper.md` section 1: "the CNN predicts it [mild] five times and is correct on
  two" - five of 347 subjects, which is a subject-level count; at slice level the CNN
  predicts mild 18 times (this rebuild), so the sentence cannot be a slice count.

Slice-level cells are still computed and reported for every combination, because they
are free once the per-slice probabilities exist, but the published comparison is
subject level and the slice cells are secondary.

## The grid

| choice | declared options | how obtained |
| --- | --- | --- |
| P: fold population | `full` (naive folds drawn on the 86,437-row manifest), `sample` (naive folds drawn on the 22,672-slice sample) | patient-grouped folds are subject-level and identical under both; verified below |
| S: torch seed | `1234`, `20261212`, `7`, `4242`, `9001` | fixed here, before any of the four new ones ran |
| A: aggregation | `mean_softmax`, `majority_vote`, `mean_logits` | post hoc from the stored per-slice probabilities, no retraining |
| L: level | `subject` (primary), `slice` (secondary) | post hoc |
| E: training budget | `1`, `2`, `3`, `5` epochs, everything else identical | declared below, before any of these fits ran |
| C: capacity | `16-32-64` (the default used everywhere above), `32-64-128`, `16-32-64-128` (a fourth block) | declared below, before any capacity fit ran |

## The budget factor, added 07:34 IST before any budget fit ran

Added at the parent agent's instruction, and fixed here before the first fit of it
exists. The reason it belongs in the grid and may govern the others: the published
grouped cells describe a model that barely trains. Its accuracy, 0.775, is the Non
Demented prevalence in this cohort, 0.777, and the paper records it predicting mild
five times in 347 subjects and being right twice. A near-total majority predictor at
three epochs of this recipe would not do that here: this rebuild's grouped arm predicts
mild twice and very mild 111 times against a support of 58, which is a model that has
learned something and is why its accuracy falls to 0.674.

So the training budget, which the frozen 09 spec records as unrecorded for this arm,
is swept over `1, 2, 3, 5` epochs at population `full` and seed `1234` only: four
budgets x two arms = eight arm-level runs (40 fold-fits). The `3`-epoch cells are the
primary run already reported and are not re-fitted. The budget probe runs **before** the
seed sweep: if the budget alone moves the cells onto the published ones, that is the
recovered construction and the seed sweep becomes a spread report rather than a search.
The grouped arm is fitted once per (seed, epochs) and reused across populations.

Fit count: 5 seeds x 5 folds x (1 grouped arm + 2 naive populations) = 75 fits, plus
the budget probe's 40 fold-fits, less the 10 primary fits already done.

## The capacity factor, added 08:25 IST before any capacity fit ran

Added at the parent agent's instruction, on the reading that the published pair of
cells cannot come from a small model at all. What that pair requires: naive accuracy
0.772 sitting at the Non Demented prior of 0.777 while naive balanced accuracy is
0.567. Accuracy at the prior with balanced accuracy well above it is a model that
spreads predictions across the rare classes and pays for it in Non Demented accuracy.
This rebuild's arm never exceeds 0.514 balanced accuracy at any budget while its
accuracy runs 0.795 to 0.870, which is the opposite shape.

The architecture is recorded only as "three convolutional blocks" in the 02 README,
with the 16/32/64 widths coming from the frozen 09 spec, which describes the recipe as
the audit's rebuild spec rather than as the arm's own code. So capacity is as
unrecorded as the seed. Declared: `16-32-64` (default, all runs above), `32-64-128`,
and `16-32-64-128` (a fourth conv block), everything else fixed at population `full`,
seed `1234`, 3 epochs, the same folds, aggregation and metrics. Three arm-level
configurations x 2 arms x 5 folds = 30 fold-fits, of which the 10 default fits already
exist.

Order: seed and population sweep first, then capacity, as instructed. Every cell of
every capacity is reported; if the published pair appears only at a higher capacity,
that capacity is reported as the recovered construction of an unrecorded choice, with
the other capacities beside it.
The grouped arm does not depend on P (same images, same subject-level fold
assignment), so it is fitted once per seed, not twice. The 10 fits already done at
seed 1234 with P=`full` are combination (full, 1234).

Declared rules for the post-hoc aggregations:
- `mean_softmax`: mean of the per-slice softmax within subject, then argmax. The
  repository's own rule.
- `majority_vote`: plurality of the per-slice argmax within subject; ties broken by
  the `mean_softmax` argmax of the same subject.
- `mean_logits`: mean of the per-slice log probabilities (log-softmax) within subject,
  then argmax. Equivalent to a geometric mean of probabilities.
- probabilities are stored as float32 per slice; nothing is rounded before argmax.

## What will be reported

For every combination (P, S, A): the four subject-level cells with their subject
bootstrap intervals (2,000 draws, seed 20261212, the repository's `metrics.py`), the
exact McNemar between the two splits, both inflation figures, and the slice-level
cells as secondary. Nothing is selected or ranked, and no combination is dropped.

A combination that reproduces the published cells is a **reconstruction of an
unrecorded choice**, and is reported as that, beside every combination that does not.
The combination that looks closest is not the headline; the table is.

## Class balance of the sample against the full manifest

The sample is every fourth slice within each series (positions 0, 4, 8, ... of 61
slices, so 16 of every 61 in every series), so it is a uniform subsample of each
series and cannot change class balance:

| class | full manifest | share | 22,672-slice sample | share |
| --- | --- | --- | --- | --- |
| non_demented | 67,222 | 0.7777 | 17,632 | 0.7777 |
| very_mild | 13,725 | 0.1588 | 3,600 | 0.1588 |
| mild | 5,002 | 0.0579 | 1,312 | 0.0579 |
| moderate | 488 | 0.005646 | 128 | 0.005646 |

The two populations therefore differ only in how many slices exist per subject for a
naive split to scatter across folds, not in class composition. Any difference the
population makes is a difference in how much within-subject redundancy a row-level
draw can leak, not a difference in the prior that accuracy is weighted by.

## Per-slice predictions

Every fit stores its per-slice probabilities for the slices it scored
(`work/run1/state/probs_<arm>_<fold>.npz`, and for the sweep
`work/sweep/probs_<P>_<S>_<arm>_<fold>.npz`), so every cell in the table can be
recomputed from slices rather than trusted from a summary.
