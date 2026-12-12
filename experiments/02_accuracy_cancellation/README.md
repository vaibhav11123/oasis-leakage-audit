# 02 The accuracy cancellation

**Paper:** section 2, "The accuracy cancellation". **Claim rows:** C01-C07, N09-N11,
and the matched-exposure rows E01-E04 (which belong to 09).

## Status: no code was delivered for this experiment

This directory holds no script. The two runs behind section 2 arrived as results, not
as code: the from-scratch CNN arm on the Kaggle export, and the matched-exposure
control. Every number they produced is a `quoted` row in `claim_table.csv`. Nothing
was written here to fill the gap.

What the two runs were, from the claim table's own notes and the paper's own text:

- **The CNN arm.** 64x64, three convolutional blocks, every fourth slice (22,672 of
  86,437), no pretraining, on the same folds, the same mean-of-softmax aggregation and
  the same bootstrap as 01. Its patient-grouped cells regenerate from the subject-score
  export (C03, C04); its slice-random cells do not (C01, C02, C05), and C06 and C07
  inherit that.
- **The matched-exposure control.** Thirty fits over 347 subjects, three seeds, five
  folds: one arm trained on the person's own acquisitions with their correct labels
  against an unexposed arm. Seed-averaged accuracy +0.0041 [-0.017, +0.026] and
  balanced accuracy +0.0560 [+0.030, +0.088]; on ten same-basin fold-seed pairs,
  +0.0115 and +0.0747 with the paired difference +0.0633 (E01-E04). That control is
  the subject of 09.

## What the paper takes from here

The cancellation itself: accuracy inflation of minus 0.3 points against 28.2 points of
balanced-accuracy inflation on the same folds (C06, C07), a McNemar of 49 against 50
with no direction at all (C05), the per-class recalls that make the arithmetic work
(N09, N10) and the prior-weighted sum that reproduces the measured change (N11).

## What would fill this directory

The CNN arm's code, or its per-slice predictions under the image-level split. Either
one would move C01 and C02 from quoted to regenerated and let 01's figure draw that
row. Until then, `reproduce.py` reports them as NOT COMPUTABLE and this README says
why, rather than shipping a re-implementation that did not produce the numbers.
