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

## Open, not contested

- **The restricted-cohort leakage rerun** is not done: the images are held elsewhere
  and the run is incomplete. The mechanism should survive the restriction, because
  within-subject redundancy does not care who sits in the control class, while the
  accuracy-side magnitude should rise. The write-up says this rather than assuming it.
