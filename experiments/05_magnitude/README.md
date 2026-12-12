# 05 The magnitude probe, and the explanation that failed

**Paper:** section 4, from "I specified a rule before computing any per-subject
outcome" to "Both describe the errors and neither predicts them". **Claim rows:**
S01, S02, N23, N24, and the person-specific movement rows N38 and N39.

## Scripts

| script | what it produces | paper name |
| --- | --- | --- |
| `rule.py` | the rule fixed before any per-subject outcome: flip predicted when the wrong-labelled acquisition is the more similar of the person's two training scans. Accuracy, sensitivity, specificity, the four confusion counts and a 2,000-draw permutation p | N23 |
| `measures.py` | six ways of reading the same comparison (standardised cosine, Euclidean, raw cosine, PCA-space cosine, profile correlation, majority vote), each with its accuracy and permutation p; the residual correlations with the similarity gap, age and the model's margin; the paired difference between the two mixed arms with a 2,000-draw bootstrap over the 70 pairs | the alternatives behind N23, and N38/N39 |
| `analyse.py` | the near-tie and low-confidence rules, fitted on one half of the people and scored on the other, against the majority baseline | N24 |
| `graded.py` | a graded similarity regression with Brier score and Pearson r | not in the paper |
| `magnitude.py` | the magnitude probe on the Route A panel: the correlation between movement toward the wrong label and the similarity gap, 2,000-draw bootstrap. Brain-interior r = -0.443 [-0.521, -0.356]; full frame r = -0.343 [-0.465, -0.210] | not a claim row; the paper's magnitude statement is S02's AUC |

## Seeds

Permutation seed 5 with 2,000 draws in `rule.py`, `measures.py` and `analyse.py`.
Bootstrap seed 11 with 2,000 draws for the paired contrasts in `measures.py`. The
magnitude probe uses `default_rng(0)` with 2,000 draws. The two covariate rules split
the people with `default_rng(42)`.

## Inputs and order

`rule.py` reads `wrong_label/out/scores_crossover.csv`, which `04/exp4.py` writes, so
04 runs first. `measures.py` and `analyse.py` read `wrong_label/out/rule_per_subject.csv`,
which `rule.py` writes. `magnitude.py` reads the crossover volumes and the export, so
it needs `04/extract.py` to have run.

## What is missing

The two held-out AUCs in S01 and S02 are not produced by any delivered script.
`rule.py` reports the accuracy of the same rule (N23); the AUCs, which are what the
paper reports for the rule and for its magnitude version, came from a run whose script
was not delivered. The paper reports S02 as a failed hypothesis, and this repository
does not try to reproduce a failure it has no code for.
