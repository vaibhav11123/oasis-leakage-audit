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
| `verify_S01_S02.py` | a check written for this repository: ranks the per-subject file `rule.py` writes by the signed similarity difference and by its magnitude, and prints its own AUC beside the published values | a verification of S01 and S02, not the code that produced them |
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

## S01 and S02: computable, not originally computed here

The two held-out AUCs in S01 and S02 are not produced by any delivered script. All four
delivered scripts evaluate boolean predictions against the flip indicator, or fit a graded
model to it; none ranks flips by a score, and there is no AUC anywhere in this directory.
`rule.py` reports the accuracy, sensitivity, specificity and confusion counts of the same
rule (N23).

They are, however, computable from delivered output: `rule_per_subject.csv` carries
`sim_wrong`, `sim_other` and `flipped`, so ranking by the signed difference (or by its
magnitude) and taking the AUC of the flip gives exactly the quantity S01 and S02 report.
`verify_S01_S02.py` does that and prints its own number beside the published values. It
is a check written for this repository, not the computation that produced them, and it
says so in its docstring. Two limits are stated there too: the published rows are per
fold on a two-fold split the delivered code does not define, and the per-subject file is
not shipped, so the check is runnable only after `rule.py` has run on the panel.

The paper reports S02 as a failed hypothesis, and this repository does not try to
reproduce a failure it has no code for.
