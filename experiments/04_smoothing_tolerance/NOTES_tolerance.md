# Tolerance arithmetic for the paired transfer-and-AUROC test

Purpose: record why 0.02 is not certifiable on this export, so the bar is not set
there again, and record what n would be needed.

## The estimator
Both quantities are recomputed inside the same resample of matched pairs, so the
deciding interval is the paired difference in unseen-person AUROC restricted to
the panel subjects. Its half-width scales as 1/sqrt(n_pairs).

## Measured half-widths (max of the two sides of the 95 percent interval)

| panel | pairs | brain-interior | full frame |
|---|---|---|---|
| CDR 0 vs CDR 0.5, sigma 6 vs 0 | 58 | 0.047 | 0.061 |
| CDR 0 vs CDR 0.5 or worse, sigma 6 vs 0 | 81 | 0.043 | 0.053 |

The 58-to-81 prediction was 0.040 and 0.052 from sqrt(58/81) = 0.846; the measured
values are within a thousandth of that. The scaling is trustworthy.

## n needed to certify a tolerance, with a true zero cost
n = 58 x (half-width at 58 / tolerance)^2

| tolerance | pairs needed (brain-interior) | pairs needed (full frame) |
|---|---|---|
| 0.045 | 63 | 96 |
| 0.02 | 320 | 539 |

So 0.02 requires 320 to 540 pairs, that is 640 to 1,080 evaluation subjects with
at least 320 in the smaller class, each with three acquisitions.

## Why this export cannot get there
A label swap that preserves class counts needs a partner of the opposite class, so
n_pairs = min(class sizes), not cohort size. This export has 264 usable
Non-demented subjects, 58 Very-mild, 21 Mild and 2 Moderate, all with at least
three MR1 repeats. Therefore:

- CDR 0 vs CDR 0.5 exactly: 58 pairs maximum (all 58 Very-mild subjects are needed).
- CDR 0 vs CDR 0.5 or worse: 81 pairs maximum (all 81 dementia subjects are needed).

No construction on this export exceeds 81 pairs. A 205-subject cohort does not
change this: it caps at min(class sizes) pairs, not at 205.

## Consequences recorded with the Route A result
- Route A (81 pairs, widened contrast) passes a 0.045 tolerance on both
  representations. It cannot pass 0.02 and was not expected to.
- The unrelated-swap control is not constructible at the widened contrast, because
  every dementia subject is in the panel and there are no spare positive-class
  donors. The control values quoted elsewhere (0.003 to 0.02 at sigma 0, 0.08 to
  0.11 at sigma 6) belong to the 58-pair contrast only.
- Do not difference the 81-pair AUROC against the 58-pair AUROC. Different panel,
  different clinical contrast, different task.
