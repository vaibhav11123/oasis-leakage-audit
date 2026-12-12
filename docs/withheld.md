# Claims held back, and why

Anything listed here is either contested, unverified, or withdrawn. None of it
appears in the write-up or in `claim_table.csv`, and none of it should be quoted
until the row that settles it lands.

## Resolved, and still not in the claim table

- **The donor arm.** Resolved, and it was a reporting problem rather than a failed
  control: its balanced accuracy is 0.500 because the arm collapses onto one class,
  not because the effect is null. The quantity the arm exists to measure, movement
  toward the wrong label, runs 0.33 to 0.46. It is not a claim row because the
  per-readout estimates with intervals have not been handed over.
- **The matched-pair effect sizes.** Resolved as a disagreement about cohorts, not
  about arithmetic: three different cohorts were being reported as one. They now
  appear as three cohorts. No single claim row, because a row would imply one cohort.

The rule applied throughout: when two computations of the same quantity disagree,
neither is reported. Marking one provisional would still put a number in front of a
reader.

## Withdrawn after measurement

- **A numeric ceiling on AUC.** Three bounds were computed from kappa and printed as
  AUC ceilings. The formula bounds agreement, not AUC; on this data the two scales
  differ by about 0.13, and one version came out at 0.631 against a 0.767
  constant-predictor baseline. Withdrawn.
- **Balanced accuracy as the stable parameter across model class** (0.455 vs 0.394).
  On four readouts of the same embeddings the spread is 0.936 against 0.911, so
  neither is stable. What survives is the ordering `lambda_AUC >= lambda_acc` in
  eleven of twelve configurations. The write-up does not claim stability.
- **The official-release image arm.** Its slice tree was built by scanning RAW,
  PROCESSED and FSL_SEG together, so processed derivatives were counted as repeat
  acquisitions. Every image number from that arm is removed rather than caveated.

## Measured, but not a claim about the world

- **The metadata channel.** A single "is MMSE blank" indicator scores AUC 1.000 on
  all 436 clinical rows. That is arithmetic, not measurement: blank CDR, MMSE and
  education are the same rows by data-entry construction. Kept out of the claim
  table because it is a warning about dataset construction, not a result.
- **The label-reliability triple.** The stage-specific kappa values were cited
  secondhand from a later paper's introduction, where a box-level statistic had been
  rewritten as a severity figure. The corrected set (Rockwood 2000) is cited in the
  write-up only where it carries an argument.

## Done, and still not restated here

- **The restricted-cohort leakage rerun** is done, on the 22,672-slice quarter sample,
  and the paper says so in those words. Its numbers are not in the delivered exports, so
  this page does not restate them: the paper's sentence and, if the table carries one, its
  row are the reference. An earlier version of this page called the rerun open and
  expected the accuracy-side magnitude to rise under the restriction. Both are gone. The
  rerun is not open, and the magnitude hypothesis failed its own pre-registered test
  (paper section 4), so the restriction is owed no magnitude prediction in either
  direction.

## Code not delivered, and therefore not in this repository

*Added for this tree. These runs produced numbers that are in the paper and in
`claim_table.csv`, marked `quoted`. Their code was never delivered, and no
reimplementation is included, because a reimplementation is not the code that ran: it
would produce numbers with no provenance of their own and could be mistaken for the
original. The runs are named here so that a reader who wants to check them knows exactly
which run to ask for.*

- **The CNN arm's slice-random cells** (run `cnn_cancellation_2026-12-12`): accuracy
  0.772 [0.729, 0.816] and balanced accuracy 0.567 [0.515, 0.793], the McNemar of 49
  against 50 at p = 1.0, and the minus 0.3 and 28.2 point inflations that follow
  (claim rows C01, C02, C05, C06, C07). The arm was run earlier and its per-slice
  predictions were not retained. Its patient-grouped cells (C03, C04) do regenerate,
  from the delivered subject-score export.
- **The pre-registered magnitude test** (claim rows F01-F10, paper section 4): the
  out-of-sample R squared and MAE in both directions, the twenty pair-level splits, the
  two RAW representations, the saturated brain-interior arm, and the fit-dependence
  figures that explain them. Fixed at 07:10 on 12 December before any number existed, run
  once, failed on every representation that could be tested. No script in this repository
  computes those numbers and the run's code was not delivered, so they are quoted rather
  than regenerated, and this page names them rather than implying otherwise.
The official-release arm (claim rows O01-O05) used to be listed here. It is not any more:
`experiments/11_official_mlp_rebuild/` holds a rebuild of that run, made once from the
public release on 2026-12-12. Read its README before quoting the numbers, because the
rebuild is not a reproduction of the published arm: it lands above the published value in
all eight cells with the same sign, and the published naive cells fall below the rebuilt
intervals. The published figures still stand as what that run reported; what exists now is
an independent rebuild that agrees on direction and disagrees on level.
The matched-exposure control (claim rows E01-E04) is in the same position as these three
and is covered in `experiments/09_exposure_control/`, whose code was reconstructed from an
archived transcript rather than delivered.
