# 09 The matched-exposure control

**Paper:** section 2, "The cancellation was attacked directly and not closed".
**Claim rows:** E01-E04.

## Status: no code was delivered for this experiment

This directory holds no script. The control ran and its numbers are in
`claim_table.csv`, marked `quoted`, but its code was not among the delivered bundles.

What the run was, from the paper and the claim rows:

- Thirty fits over 347 subjects: three seeds, five folds, one arm trained on the
  person's own acquisitions with their correct labels against an unexposed arm.
- Seed-averaged, accuracy moves +0.0041 [-0.017, +0.026] and balanced accuracy +0.0560
  [+0.030, +0.088] (E01).
- On the ten same-basin fold-seed pairs, balanced accuracy +0.0747 with sd 0.1344,
  t95 [-0.0214, +0.1709], positive in 7 of 10 at sign test p 0.172, against +0.0115
  [-0.0211, +0.0440] for accuracy (E02).
- The paired difference between the two movements is +0.0633 [-0.0321, +0.1586] (E03).
- Across the four CDR classes the exposure reproduces the audit's per-class
  directions in sign, r = 0.81, at a fifth or less of the magnitude (E04).
- 25 of the 30 fits pick Non Demented, which is why the control cannot be separated
  from fit noise at this size.

## What would fill this directory

The control's code, or its per-fit outputs (thirty rows: seed, fold, accuracy, balanced
accuracy, per-class recall). Either would let a reader recompute E01 to E03 instead of
taking them on trust. Neither arrived, and nothing here imitates them.
