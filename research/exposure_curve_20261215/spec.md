# Probe: exposure_curve_20261215

Status: pre-registered 2026-12-15, before any scoring. The design, the eligibility counts and the
dose grid below were written from the export's member names and from arithmetic on them; no image
had been decoded and no score computed when this file was committed.

## 1. Question

On a fixed evaluation panel and a fixed training budget, how does the patient-level score change as
the training gallery gains other acquisitions of the evaluated patients?

This is the curve the audit could not produce: the OASIS arms compare a slice-random split against a
patient-grouped one, which changes two things at once, the unit of the split and how much of each
patient the training set holds. Here the evaluation panel, the evaluation slices, the gallery size,
the per-class composition and the positions are held fixed, and the only thing that moves is how
many of the evaluated patient's own slices are in the gallery.

## 2. Data

The Kaggle 2D slice export, `ninadaithal/imagesoasis`, asserted to hash to
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0` before any decode. 86,437
JPEGs, 347 patients, 1,417 acquisitions, every acquisition holding the same 61 stored slice
positions, 100 to 160.

## 3. Eligibility, counted before scoring

Counted from the archive's member names only:

- 1,417 acquisitions, every one of them 61 slices, so no acquisition is partial.
- 347 patients. Every patient holds at least two complete acquisitions in one visit: 328 hold one
  session, 19 hold two.
- Complete acquisitions per eligible session: 318 sessions hold four, 45 hold three, 2 hold two, one
  holds six.
- Class supports: 266 non-demented, 58 very mild, 21 mild, 2 moderate.

**Evaluation panel: all 347 patients. No patient is excluded and no class is dropped.**

## 4. The fixed panel

- Session: the patient's lowest-numbered session that holds at least two complete acquisitions.
- Evaluation acquisition: the lowest-numbered complete acquisition in that session.
- Exposure acquisition: the next complete acquisition in the same session. It is a different
  acquisition of the same visit, never the evaluation acquisition.
- Evaluation slices: the 13 stored positions 100, 105, 110, ..., 160. That is 4,511 evaluation
  slices, identical at every dose and in every fold.

No evaluation image is in any gallery, at any dose, in any fold.

## 5. Representation and scoring

16x16 grayscale, Pillow BOX resize, 256 raw uint8 values scaled by 1/255; squared Euclidean
distance; 5-NN with k = 5 and ties broken by gallery index. The representation has no fitted
parameters, so nothing is fitted on the evaluation panel. A projection fitted on the data would have
to be fitted on the training-only base and held fixed within each fold; this probe does not use one,
and that is a limit rather than a choice (section 10).

Per evaluation slice, the five neighbours vote, each vote 1/5. A patient's vote fractions are the
mean over that patient's 13 evaluation slices, and the patient's prediction is the argmax. Reported
per dose: patient-level accuracy, balanced accuracy as the mean of the four per-class recalls, and
recall per class.

## 6. Folds and the base gallery

Five patient-disjoint folds, stratified by class, seed 20260615. For fold f the base gallery is
every one of the 61 slices of the evaluation acquisition of every patient not in f, so a fold holds
about 278 patients and about 16,958 gallery rows. The base gallery is identical at every dose.

## 7. Doses and the replacement rule

Doses 0, 1, 2, 4 and 8 exposure slices per evaluation patient. A patient's exposure slices are taken
from the exposure acquisition at the first d of the 13 evaluation positions in position order, so the
dose sets are nested by construction: dose 1 is contained in dose 2, which is contained in dose 4,
and so on.

At dose d, for each evaluation patient, d gallery rows are removed and d exposure slices are added.
A removed donor must match its replacement on class and on stored position. Donors are assigned
globally within a fold, in a fixed patient order, each gallery row removed at most once. Gallery row
count and per-class counts are therefore identical at every dose.

Every fit exposes the whole evaluation panel of its fold, because every evaluated patient's exposure
slices enter that fold's gallery together. **The estimate is therefore the effect of exposing the
panel, not of one patient's own scans with everything else held fixed.**

## 8. Asserted before any score is read

- zero patient overlap between the evaluation panel and the base gallery at dose 0;
- no evaluation image in any gallery at any dose;
- identical evaluation rows at every dose;
- equal gallery row count and equal per-class gallery counts at every dose;
- every replacement matches its donor on class and stored position;
- dose sets nested, 1 in 2 in 4 in 8;
- no gallery row removed twice in one fold.

## 9. Uncertainty

Paired patient bootstrap, 1,000 resamples, seed 20260615. Each draw resamples patients, recomputes
per-class recall and balanced accuracy inside the draw for every dose, and takes the change from
dose 0 on the same patients. Percentile 95 per cent intervals. The interval is conditional on the
chosen folds and gallery construction, and says so.

Every dose is reported, including a flat or a negative one.

## 10. Limits stated in advance

- The panel is the whole export. There is no held-out cohort, so this is a curve on OASIS, not a
  generalisation result.
- 16x16 raw pixels with 5-NN is a coarse instrument. The curve is a property of this representation.
- Exposure slices sit at the same stored positions as the evaluation slices, so position is held
  constant by design and cannot explain a dose effect.
- Two moderate patients cannot support a class-specific estimate; their recall is reported and
  should not be read as a rate.
- The estimate is the effect of exposing the panel (section 7), and it is conditional on the folds.

## 11. What is published and what is not

Into the repository: `outputs/inventory.json`, `outputs/panel.json` (patient list, folds,
acquisition assignments and the donor map, no per-patient scores), `outputs/curve_cells.json` (per
fold and dose), `outputs/curve_pooled.json`, `outputs/curve.csv` (the aggregate the figure is drawn
from), `outputs/curve.png`, and the input hashes, seeds and command in `config.json`.

Outside the repository, in the private data root: per-patient predictions at every dose.
