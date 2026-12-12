# 10 Age- and sex-matched pair test, and the atrophy baseline

**Paper:** none directly, but it is the pair-universe accounting behind the paragraph
in section 5 that says the matched-pair disagreement was three different cohorts
rather than one cohort measured three ways. See also `docs/withheld.md`.
**Claim rows:** none. A row would imply one cohort, which is exactly the mistake the
accounting exists to prevent.

## Scripts

| script | what it produces |
| --- | --- |
| `01_pair_universe_and_volume_baseline.py` | the pair table: exact-age and exact-sex pairs (192) with the disjoint maximum matching (56) and the multiplicity table, the same at 1, 2 and 3 year tolerance, and the fraction of pairs where the impaired member ranks higher for nWBV, eTIV, ASF and the age control, each with a Clopper-Pearson interval, a within-pair permutation p and a cluster bootstrap over healthy subjects; also the measured null at tolerance above 0 and unmatched AUCs. Writes `pair_stats.json` and `pair_table.csv` |
| `02_demographic_ceiling.py` | the demographics-only sentence: leave-one-out age-and-sex classifier on the 235 CDR-labelled subjects, 4-class accuracy 0.600 and binary 0.643 with bootstrap intervals, balanced accuracy, per-class recall, majority baseline, in-sample ceiling, best single age threshold |
| `03_model_pair_test.py` | the matched-pair statistic on the 138 pairs that survive the export intersection, for the linear arm, the CNN arm, nWBV, eTIV and the age control; the export accounting and CDR-to-class cross-tab; the MR2 contamination check; the same-fold sensitivity; unmatched AUCs; within-pair rank agreement between each arm and atrophy. Writes `model_pair_stats.json` and `pair_table_scores.csv` |
| `04_paired_comparisons.py` | exact McNemar on the same pairs for linear against nWBV, CNN against nWBV and linear against CNN; conditional accuracy on the pairs where nWBV ranks the wrong member and where it ranks the right one; the same split by impaired rating and by same-fold against cross-fold |
| `05_age_share_and_cohort_composition.py` | cohort composition (266 non-demented is 119 with documented CDR 0 plus 147 never assessed), the correction that 37 CDR-0 subjects are aged 33 to 59, the share of each score's discrimination that is age and sex, and the same AUCs restricted to subjects aged 60 and over |

## Seeds

20261212 for every permutation and bootstrap. 5,000 permutation and 2,000
cluster-bootstrap draws in 01; 20,000 and 20,000 in 03; 5,000 bootstrap draws in 02.
A bootstrap interval can move in the last digit if the count changes; nothing else
depends on the seed.

## Inputs

The OASIS-1 clinical table (`oasis_release/oasis_cs.txt`) and the per-subject score
export (`predictions/oasis_subject_scores_kaggle-9d892b4f.csv`). Neither is shipped;
the first needs an OASIS account, the second is derived from the Kaggle export.

## Why this is not one of the nine numbered experiments

The paper's shape names nine. This run does not fit any of them: it is a pair and
atrophy accounting rather than a leakage, identity or cancellation experiment, and its
numbers are deliberately not in the claim table. It is here because it ran, and
because the paragraph in section 5 that resolves the matched-pair disagreement rests
on it. If the nine are meant to be exhaustive, this directory is the one to move.
