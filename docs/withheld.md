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
- **The official-release MLP figures** (run `official_mlp_2026-12-12`): 0.937 accuracy
  and 0.924 balanced accuracy under the naive slice split, 0.607 and 0.549 under the
  patient-grouped split, and per-class recalls 0.967 and 0.881 against 0.733 and 0.364
  (claim rows O01-O05). A different release, a different pipeline, and no code in the
  delivered bundles.
- **The similarity rule's held-out AUCs** (run `similarity_rule_2026-12-12`, claim rows
  S01 and S02). These are computable from delivered output but are not the original
  computation, and the values are not restated here. The computation is two lines: rank
  the subject-arm rows of `rule_per_subject.csv`, which `rule.py` writes, by the signed
  similarity difference and then by its magnitude, and take the AUC of the flip
  indicator. No delivered script does that, the per-subject file itself is not shipped,
  and the published rows are per fold on a two-fold split that the delivered code does
  not define. `experiments/05_magnitude/verify_S01_S02.py` performs that ranking and
  prints its own AUC beside the published values whenever the per-subject file is
  present; it is a check written for this repository, not the code that ran.

The matched-exposure control (claim rows E01-E04) is in the same position as these three
and is covered in `experiments/09_exposure_control/`, whose code was reconstructed from an
archived transcript rather than delivered.
