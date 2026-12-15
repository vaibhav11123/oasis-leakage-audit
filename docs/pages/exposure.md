# Exposure: a fixed panel, a fixed gallery, and whose slices are in it

`docs/figures/fig_exposure_curve.pdf`, drawn by `research/exposure_curve_20261215/fig.py` from the
probe's own outputs.

The probe asks one question a leakage audit can answer and a benchmark cannot: on an evaluation
panel that never changes, with a gallery whose size and class composition never change, what does it
do to a patient's score when the gallery carries that patient's other slices?

## What the design actually does

Every one of the 347 patients has at least two complete acquisitions in one visit, so each patient
contributes an evaluation acquisition, its lowest-numbered one, and an exposure acquisition, the next.
The evaluation panel is the 13 stored positions 100, 105, ..., 160 of the evaluation acquisition,
4,511 slices, identical at every dose. Five patient-disjoint folds, stratified by class, seed
20260615. A fold's gallery is all 61 slices of the training-only patients' evaluation acquisition.

At dose d, d gallery rows per evaluated patient are removed and d exposure slices of that same
patient are added, and every removal is matched to its replacement on class and stored position. The
gallery's row count and its per-class counts therefore do not move between doses: what changes is
whose rows they are. That is the quantity, and it is why the probe is a controlled exposure response
rather than a comparison of two galleries. The readout is fixed, a 5-NN vote over 16x16 grayscale
features with squared Euclidean distance, and a patient's prediction is the argmax of its mean vote
fractions over its 13 evaluation slices. No model is fitted anywhere in the probe, so nothing here
depends on training a network.

## The result

| dose, slices per evaluated patient | accuracy | balanced accuracy | change in accuracy points | change in balanced-accuracy points |
| --- | --- | --- | --- | --- |
| 0 | 0.7522 | 0.2731 | | |
| 1 | 0.7550 | 0.2774 | +0.29 [0.00, 0.86] | +0.43 [0.00, 1.50] |
| 2 | 0.7550 | 0.2774 | +0.29 [0.00, 0.86] | +0.43 [0.00, 1.50] |
| 4 | 0.7752 | 0.2907 | +2.31 [0.86, 3.75] | +1.76 [0.38, 3.25] |
| 8 | 0.8646 | 0.5476 | +11.24 [7.78, 14.41] | +27.45 [11.39, 43.06] |

Intervals are paired patient bootstraps against dose zero, 1,000 draws, seed 20260615, resampling
patients and recomputing per-class recall and balanced accuracy inside each draw. They are
conditional on the five folds and on the gallery construction.

The curve is flat to two slices, small at four and large at eight. The class denominators are 266,
58, 21 and 2 patients, and the recalls behind the balanced-accuracy column move from 0.959, 0.086,
0.048 and 0.000 at dose zero to 1.000, 0.500, 0.190 and 0.500 at dose eight, so the gain is not the
majority class alone. Two of those denominators are small enough that a single patient moves a
recall by a visible amount: the mild class has 21 patients and the moderate class has 2.

## What the design checks found

Nine checks, all passing, recorded in `outputs/curve_cells.json` and re-derived by `verify.py`:

- zero patient overlap between the panel and the base gallery at dose zero;
- no evaluation image in any gallery at any dose, checked by image identity rather than by count;
- identical evaluation rows across doses, by a hash of the query matrix per fold;
- equal gallery row count and equal per-class counts at every dose;
- every replacement matching its donor on class and stored position;
- dose sets nested, one inside two inside four inside eight;
- no gallery row removed twice within a fold;
- zero unmatched replacements, so no class or dose needed a shortfall;
- every fold carrying every dose exactly once.

`verify.py` re-checks 69 structural values from the outputs: the panel assignments, the fold
partition, the gallery arithmetic, the asserts, and every arithmetic relation inside the curve.

## What is claimed, and what is not

The claim is the size of this one is at the level the controls support: a panel-wide exposure
response for this representation and this cohort, under a replacement protocol that holds panel,
gallery size and class composition fixed. It is not a mechanism, and it is not a clinical effect.

The same-export study of this Kaggle export already documents naive split overlap on the same
patient and file counts ([Santhoshkumar and Lanitha](https://www.nature.com/articles/s41598-026-77108-1)),
and the patient-history line of work asks what exposure to a patient's earlier records does to
predictions about that patient ([Knolle et al.](https://arxiv.org/abs/2609.17223)). This probe sits
between them: it measures a dose-response under a controlled replacement, on a fixed panel, with no
model fit, and it says nothing about a new cohort or a new representation.

**The sham was not run.** The highest-value control would replace the same slots with unrelated
acquisitions matched by class and position, keeping panel, slot list and reference arm, and contrast
same-person replacement minus unrelated replacement at a dose fixed before scoring. It needs the
slices themselves: the probe's retained outputs are per-patient predictions at each dose
(`~/oasis-audit-data/exposure_curve_20261215/predictions_dose*.csv`), and a new assignment of gallery
rows cannot be computed from them. Checked 2026-12-15: the verified export `441c7790` and the 42,334
decoded images the curve was built from are not on this machine, and the data root holds the
predictions and the window-removal work only. So the sham is recorded as not run, with its design
above and its requirement named, and the existing curve stands as a valid estimate of the
replacement protocol it did run.

## Evidence

| what | where |
| --- | --- |
| the panel, the folds and the exposure assignment | `claim_table.csv` W01, `outputs/panel.json` |
| the gallery, held fixed across doses | `claim_table.csv` W02, `outputs/curve_cells.json` |
| the score at dose zero, four and eight | `claim_table.csv` W03, W04, W05 |
| the paired change at dose eight | `claim_table.csv` W06 |
| the curve and its intervals | `research/exposure_curve_20261215/outputs/curve.csv`, `curve_pooled.json` |
| the nine design checks | `research/exposure_curve_20261215/outputs/curve_cells.json` |
| the run and its inputs | `docs/RUNS.md`, `research/exposure_curve_20261215/spec.md` |
| the canvas | `docs/figures/fig_exposure_curve.pdf`, drawn by `research/exposure_curve_20261215/fig.py` |
