# The matched exposure sham: specification, frozen before any score

**Run id:** `exposure_sham_20261215`. **Status:** specified and not run. **Blocks:** nothing; it is a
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
  eligible repeat acquisition at the same stored position and the same class; a donor may fill at most
  one slot per fold; the donor must not be the evaluated patient and must not share the evaluated
  patient's fold.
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
6. Every donor is outside the evaluated patient's fold, and no donor fills two slots in a fold.

## Why it is not run here

The curve's own outputs are per-patient predictions at each dose; they cannot generate a replacement
assignment that was never run. The sham needs the decoded export, which is on this machine at the
verified sha256, and a full decode-and-score pass per arm. That pass has not been executed in this
work order, so the experiment is specified and open rather than claimed.
