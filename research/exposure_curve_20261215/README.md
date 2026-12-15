# The fixed-budget exposure curve

**Question.** On a fixed evaluation panel, a fixed training gallery and the same evaluation slices
at every dose, how does the patient-level score change as the gallery gains other acquisitions of
the evaluated patients?

**Claim rows:** W01 to W06. **One graphic:** `docs/figures/fig_exposure_curve.pdf`, drawn by
`fig.py` in this directory; the long-form page is `docs/pages/exposure.md`.

**The sham is not run.** The same-budget control, unrelated acquisitions matched by class and
position in the same slots, needs the slices: the retained outputs here are per-patient predictions
at each dose, and a new assignment of gallery rows cannot be computed from them. Checked 2026-12-15,
the verified export `441c7790` and the 42,334 decoded images are not on this machine. **Design and eligibility are frozen in `spec.md`**, written and committed
before any image was decoded or any score computed.

## The design in one paragraph

Every one of the 347 patients holds at least two complete acquisitions in one visit, so each patient
contributes an evaluation acquisition (the lowest-numbered) and an exposure acquisition (the next
one) from the same session. The evaluation panel is the 13 stored positions 100, 105, ..., 160 of the
evaluation acquisition: 4,511 slices, identical at every dose. Five patient-disjoint folds,
stratified by class, seed 20260615. A fold's gallery is all 61 slices of the training-only patients'
evaluation acquisition, 16,775 to 17,019 rows depending on the fold, identical at every dose. At dose
d, d gallery rows per evaluated patient are removed and d exposure slices added, every removal
matching its replacement on class and stored position, so the gallery size and its class composition
never move. The representation is 16x16 grayscale, squared Euclidean, 5-NN; a patient's prediction is
the argmax of its mean vote fractions over its 13 evaluation slices.

## The result

| dose, slices per evaluated patient | accuracy | balanced accuracy | Δ accuracy | Δ balanced accuracy |
| --- | --- | --- | --- | --- |
| 0 | 0.7522 | 0.2731 | | |
| 1 | 0.7550 | 0.2774 | +0.29 pts [0.00, 0.86] | +0.43 pts [0.00, 1.50] |
| 2 | 0.7550 | 0.2774 | +0.29 pts [0.00, 0.86] | +0.43 pts [0.00, 1.50] |
| 4 | 0.7752 | 0.2907 | +2.31 pts [0.86, 3.75] | +1.76 pts [0.38, 3.25] |
| 8 | 0.8646 | 0.5476 | +11.24 pts [7.78, 14.41] | +27.45 pts [11.39, 43.06] |

Intervals are paired patient bootstraps, 1,000 draws, seed 20260615, resampling patients and
recomputing per-class recall and balanced accuracy inside each draw. They are conditional on the five
folds and the gallery construction.

The curve is flat to two slices, small at four and large at eight. Per-class recall at dose 8 is 1.000
non-demented, 0.500 very mild, 0.190 mild and 0.500 moderate against 0.959, 0.086, 0.048 and 0.000 at
dose zero, so the gain is not only the majority class moving.

## What the design checks found

All nine checks pass and are recorded in `outputs/curve_cells.json`:

- zero patient overlap between the panel and the base gallery at dose zero;
- no evaluation image in any gallery at any dose, checked by image identity, not by count;
- identical evaluation rows across doses, by a hash of the query matrix per fold;
- equal gallery row count and equal per-class counts at every dose;
- every replacement matching its donor on class and stored position;
- dose sets nested, one in two in four in eight;
- no gallery row removed twice in a fold;
- zero unmatched replacements, so no class or dose needed a shortfall;
- every fold carrying every dose exactly once.

`verify.py` re-checks 69 structural values from the outputs: the panel assignments, the fold
partition, the gallery arithmetic, the asserts, and every arithmetic relation inside the curve.

## How to run

```
python3 research/exposure_curve_20261215/run.py inventory   # member-name counts, no decode
python3 research/exposure_curve_20261215/run.py panel       # acquisitions, folds, positions
python3 research/exposure_curve_20261215/run.py score       # decode, gallery, every dose (~1 min)
python3 research/exposure_curve_20261215/run.py curve       # pooling, bootstrap, figure
python3 research/exposure_curve_20261215/verify.py
```

Input: `/home/sandbox/oasis/imagesoasis.zip`, sha256 `441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`,
asserted before the first decode. Seeds and every parameter are in `config.json`.

## What is published and what is not

In this folder: `outputs/inventory.json`, `outputs/panel.json` (patient, fold and acquisition
assignments; no scores), `outputs/curve_cells.json`, `outputs/curve_pooled.json`, `outputs/curve.csv`
and `outputs/curve.png`. Per-patient predictions at every dose stay in the private data root,
`~/oasis-audit-data/exposure_curve_20261215/`, because they are per-patient.

## Limits, stated with the result

- Every fit exposes the whole evaluated panel of its fold, so this is **the effect of exposing the
  panel**, not of one patient's own scans with everything else held fixed.
- The panel is the whole export. There is no held-out cohort: this is a curve on OASIS.
- 16x16 raw pixels with 5-NN is a coarse instrument, and the curve is a property of that
  representation.
- Exposure slices sit at the same stored positions as the evaluation slices, so position is held
  constant by design and cannot explain the effect.
- Two moderate patients cannot support a class-specific estimate; the 0.500 moderate recall at dose 8
  is one of two people.
- The intervals are conditional on the folds and on the gallery construction.
