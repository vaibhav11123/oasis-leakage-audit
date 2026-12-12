# Pre-registration: does smoothing explain the readout?

Written before any number from this test was computed. Timestamp: 2026-12-12 09:00 IST.
Model under test: the readout chain, not the CNN. Every number produced here is labelled
with that.

## The question

Is the readout's success explained by a smoothing of the image rather than by structure in
it? The test is whether a one-parameter smoothing of the input, with its width fitted on
some people, reproduces both of the readout's outcomes on people it was never fitted on,
closely enough that "it works because it smooths" is the better explanation.

## What is compared

One chain, two inputs.

- Chain, identical in both arms: native RAW slices at their own resolution, per-slice head
  mask and interior mask by distance-transform erosion, acquisition-level crop, bilinear
  resize to 24 x 24, 61 planes interpolated to 24, 12^3 block mean to 1,728 features,
  per-feature standardisation from the training rows with sd floored at 1e-6, logistic
  regression C = 1.0, max_iter 3000.
- Model arm: the chain on the unsmoothed image (sigma = 0).
- Smoothing arm: the same chain on the image pre-smoothed with a 2D Gaussian of width
  sigma, applied at native resolution before masking, cropping and resampling.

The mask and the crop are taken from the unsmoothed image and reused for every sigma, so
that sigma changes the intensity field and nothing else. This is deliberate: it keeps the
comparison to one parameter and removes mask geometry as a second moving part.

Kernel dimensionality: 2D in-plane, because a slice model sees slices. The slice is the
plane at fixed position along the A-P axis of the release volume, so its two in-plane
spacings are 1.25 mm (rows) and 1.00 mm (cols). A 3D isotropic arm is run as a secondary
and reported beside the 2D arm, so the dimensionality is stated rather than implied.
Sigma is reported in millimetres, with the pixel spacings above, and in pixels.

## Sigma grid, fixed now

Eight values, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0 mm. No value is added, removed or
moved after seeing a number. If the fitted value lands on either edge of the grid, that is
reported as an edge hit and the grid is not extended.

## People and the split

- AUROC arm: every subject in the OASIS-1 cross-sectional release whose MR1 session has
  mpr-1, mpr-2 and at least three repeats, and whose CDR is documented in the release
  workbook (CDR 0 against CDR 0.5 or worse). Rows: mpr-1 and mpr-2 for each subject.
- Transfer arm: the 162-person Route A panel, its A, B and held-out acquisitions.
- Split: one split, seed 0, stratified by class. Each person goes to the fitting half or
  the untouched half. Panel pairs are assigned together, by the pair's positive member, so
  a pair never straddles the halves.
- Sigma is fitted on the fitting half only, by AUROC computed with patient-grouped 5-fold
  CV inside that half.
- Everything that decides the verdict is then measured on the untouched half, which
  contributed nothing to the sigma fit. The fitting-half values are reported beside them
  in the same table, so a sigma chosen on the same people it is judged on cannot be read
  as an out-of-sample result.

## The two outcomes, measured in the same run

1. AUROC on the untouched half's subjects, patient-grouped 5-fold CV, readout fitted inside
   each fold.
2. Transfer: the arm-10 movement toward the wrong label on the untouched half's panel
   people, using the readout fitted on the panel's A and B rows for both arms, which is the
   published protocol. The readout is not refitted on half a panel because the movement
   statistic is unstable at 80 training people; that instability is already recorded in the
   predictive run and is not revisited here.

Both are produced by one script into one output file. The script has no switch that emits
one without the other.

## Tolerance and decision rule, fixed now

Paired bootstrap over the untouched half's people, 2,000 draws, of the difference
(smoothing arm minus model arm) in AUROC and in transfer.

- **Smoothing explains the readout** if both paired 95 percent intervals lie inside the
  pre-stated band, AUROC within plus or minus 0.02 and transfer within plus or minus 0.05,
  and the point estimates do not favour the model in either outcome.
- **Smoothing does not explain the readout** if either interval excludes zero with the
  model ahead, that is, the model's advantage is larger than the band.
- **Inconclusive** otherwise, and it will be reported as inconclusive.

No tuning to reach a verdict. If smoothing explains it, that is the finding and it goes in
the paper as one; if it does not, that is the stronger finding and it also goes in.

## What would make this test unable to answer

Stated in advance so it cannot be discovered selectively afterwards:

- If the fitted sigma lands on an edge of the grid, the estimate is not bracketed and that
  is reported as a limit on the answer, not as an answer.
- If the untouched half's AUROC intervals are wider than the tolerance band, the test
  cannot distinguish "within tolerance" from "inconclusive", and that will be said.
- The transfer arm rests on 81 untouched people at most; a paired interval wider than
  plus or minus 0.05 on that arm means the transfer half of the rule is undecided.
