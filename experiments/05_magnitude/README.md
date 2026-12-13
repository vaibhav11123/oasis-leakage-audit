# 05 The magnitude probe, and the explanation that failed

**Paper:** section 4, from "I specified a rule before computing any per-subject
outcome" to "worse than one that reports the failure". **Claim rows:** S01, S02, N23,
N24, the person-specific movement rows N38 and N39, and F01-F10 for the pre-registered
magnitude test, whose run is in `experiments/12_routeA_predictive/` rather than here. F01
to F09 are backed by that package; F10, the note about the run's first leaky version, is
unbacked by anything and is quoted.

Section 4 also reports a magnitude test that no script here computes: out-of-sample R
squared and MAE against the training-mean baseline, fixed at 07:10 before any number
existed, over twenty pair-level splits and two RAW representations, with the brain-interior
arm saturating instead of yielding a slope. Those numbers are not in the delivered exports,
so they are carried in the claim table rather than regenerated here. The magnitude
hypothesis failed that test on every representation that could be tested, and this
directory's own two failures (S02's held-out AUC and N24's two threshold rules) are the
earlier, post-hoc half of the same story.

## Scripts

| script | what it produces | paper name |
| --- | --- | --- |
| `rule.py` | the rule fixed before any per-subject outcome: flip predicted when the wrong-labelled acquisition is the more similar of the person's two training scans. Accuracy, sensitivity, specificity, the four confusion counts and a 2,000-draw permutation p | N23 |
| `measures.py` | six ways of reading the same comparison (standardised cosine, Euclidean, raw cosine, PCA-space cosine, profile correlation, majority vote), each with its accuracy and permutation p; the residual correlations with the similarity gap, age and the model's margin; the paired difference between the two mixed arms with a 2,000-draw bootstrap over the 70 pairs | the alternatives behind N23, and N38/N39 |
| `analyse.py` | the near-tie and low-confidence rules, fitted on one half of the people and scored on the other, against the majority baseline | N24 |
| `graded.py` | a graded similarity regression with Brier score and Pearson r | not in the paper |
| `held_out_graded.py` | the two-fold held-out evaluation of the graded flip model: the 140 subjects permuted with `default_rng(42)` and split 70 and 70 by subject, an unregularised two-parameter logistic fitted on one half and scored on the other, held-out AUC and Brier per fold for the signed difference and for the magnitude of the gap | S01 and S02 |
| `magnitude.py` | the magnitude probe on the Route A panel: the correlation between movement toward the wrong label and the similarity gap, 2,000-draw bootstrap. Brain-interior r = -0.443 [-0.521, -0.356]; full frame r = -0.343 [-0.465, -0.210] | not a claim row; the paper's magnitude statement is S02's AUC |

## Seeds

Permutation seed 5 with 2,000 draws in `rule.py`, `measures.py` and `analyse.py`.
Bootstrap seed 11 with 2,000 draws for the paired contrasts in `measures.py`. The
magnitude probe uses `default_rng(0)` with 2,000 draws. The two covariate rules split
the people with `default_rng(42)`.

## Inputs and order

`rule.py` reads `wrong_label/out/scores_crossover.csv`, which `experiments/04_smoothing_tolerance/exp4.py` writes, so
04 runs first. `measures.py` and `analyse.py` read `wrong_label/out/rule_per_subject.csv`,
which `rule.py` writes. `magnitude.py` reads the crossover volumes and the export, so
it needs `experiments/04_smoothing_tolerance/extract.py` to have run.

## Two models, two different numbers

This is the distinction that caused trouble once, so it is stated plainly.

- **`rule.py` fits nothing and holds nothing out.** It applies the step rule (flip iff the
  wrong-labelled acquisition is the more similar of the person's two training scans) to all
  280 subject-arm observations and reports the accuracy of that rule, 0.732, with
  sensitivity, specificity, the confusion counts and a permutation p. That is an in-sample
  number over the whole panel: no fold split, no held-out half. It is claim row N23.
- **`held_out_graded.py` fits a graded model and holds half the people out.** A
  two-parameter logistic of flip probability on the signed similarity difference,
  unregularised, BFGS on mean log loss, fitted on one half of the 140 subjects and scored
  on the other. The 140 subjects are permuted with `default_rng(42)` and split 70 and 70
  by subject, so each half holds 140 subject-arm rows; the halves are then swapped and the
  fit repeated. That gives held-out AUC 0.815 and 0.792 with Brier 0.1805 and 0.1889 for
  the signed difference (claim row S01), and 0.470 and 0.453 with Brier 0.2512 and 0.2505
  for the magnitude of the gap (S02). The gap model is the failed hypothesis: magnitude
  carries nothing and only direction carries the flip.

0.732 is not a held-out number and must not be set beside 0.815 and 0.792 as if it were.

The input to `held_out_graded.py` is `measures_per_subject.csv`, which `measures.py`
writes and which carries the per-subject diagnosis on every row. It is regenerated by
running `rule.py` and then `measures.py` on the panel, and it cannot be distributed.
