# The matched exposure sham: specification, frozen before any score

**Run id:** `exposure_sham_20261215`. **Status:** run 2026-12-15 on the verified export. **Blocks:** nothing; it is a
separate contrast on the same panel and leaves `exposure_curve_20261215` untouched.

## The question

The curve replaces gallery rows with other acquisitions of the evaluated patient. This contrast asks
whether the effect is the identity of those rows or merely the act of replacing them: replace the same
slots, at the same dose, with acquisitions of unrelated patients matched on class and stored position.

## What is frozen before scoring

- **Panel and folds:** the 347 evaluated patients and the five patient-disjoint folds of
  `exposure_curve_20261215`, seed 20260615, unchanged.
- **Dose:** eight slices per evaluated patient, fixed here and not chosen after seeing either arm.
- **Slots:** the same slot list in both arms, produced by the same deterministic selector with the
  same seed, so the arms differ only in whose acquisitions fill the slots.
- **Donor eligibility:** unrelated patients outside the evaluated patient's fold; a donor must have an
  eligible repeat acquisition at the same stored position and the same class; the donor must not be the
  evaluated patient and must not share the evaluated patient's fold.
- **Donor multiplicity, revised before any score was read:** the first version of this spec allowed a
  donor to fill at most one slot per fold. That rule empties the donor pool in the minority classes
  (Very mild has 12 patients per fold, Mild 4 or 5, Moderate 0 or 1) and left 1394 of 2768 slots
  unfilled on the first pass, which degrades the contrast instead of testing it. The rule is replaced
  by a round-robin over the eligible donors for each class and position, so every slot is filled and
  both arms carry the same dose and the same gallery composition. Donor multiplicity by class stays a
  secondary, as the spec already required.
- **Matching:** class and stored position must both match. An unmatched slot is not filled and is
  counted; if any class cannot be matched in a fold, that fold's contrast is reported as unmatched
  rather than silently degraded, and a reduced common panel would be a separately scoped analysis with
  both arms recomputed.
- **Readout:** 5-NN, 16x16, squared euclidean, the same representation and tie rule as the curve.
  Nothing is fitted.
- **Primary contrast:** same-person replacement minus unrelated replacement, at dose eight, on paired
  patient-level accuracy and balanced accuracy in percentage points, with a patient-level interval.
- **Secondary:** donor multiplicity by class, and the dose-zero baseline as a diagnostic only.

## Design checks that must pass before any score is read

1. Both arms use identical slot lists, by hash.
2. Gallery size, class counts and position counts are equal within a fold and across arms.
3. No evaluated query image appears in either arm's gallery.
4. Zero patient overlap between the panel and the base gallery at dose zero.
5. One prediction per evaluated patient per arm.
6. Every donor is outside the evaluated patient's fold.
7. Arm A reproduces the curve's recorded dose-8 per-patient predictions exactly. Without this the two
   arms are not a matched substitution of the curve's own arm and no contrast is read.

## Result, 2026-12-15

Run on the verified export at sha256 441c7790 from a clean checkout. All seven design checks pass and
every slot is filled (unmatched slots: 0). Arm A reproduces the curve's dose-8 per-patient predictions
exactly, which is what makes the two arms a matched substitution of the curve's own arm.

| arm | accuracy | balanced accuracy |
| --- | --- | --- |
| dose zero | 75.22 | 27.31 |
| same-person replacement (the curve's dose 8) | 86.46 | 54.76 |
| unrelated replacement, same slots, same dose | 75.50 | 27.74 |

Primary contrast, same-person minus unrelated, paired patient bootstrap over 2000 draws: **+10.95
accuracy points** (95% interval 7.78 to 14.12) and **+27.02 balanced-accuracy points**. Unrelated
replacement against dose zero is +0.29 accuracy points (interval 0.00 to 0.86) and +0.43
balanced-accuracy points.

Reading: the curve's dose-8 gain is carried by the identity of the inserted acquisitions, not by the
act of replacing gallery rows. Filling the identical slots at the identical dose with unrelated
patients' acquisitions moves the readout by a third of a point, inside the interval that includes zero.
The effect is the evaluated patient's own repeat acquisition entering the neighbour set.

Per-patient predictions for both arms are participant-linked and stay outside the repository at
`~/oasis-audit-data/exposure_sham_20261215/per_patient.json`; only aggregates are committed.
