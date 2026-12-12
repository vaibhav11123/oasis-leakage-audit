# Age-and-sex-matched pair test: scripts

Five scripts, source only. Each prints the numbers that appear in the paper; nothing is
hard-coded except the seeds. `python3`, `numpy`, `scipy`; no torch, no GPU.

| script | result it produces |
| --- | --- |
| `01_pair_universe_and_volume_baseline.py` | The pair table: exact-age and exact-sex pair count (192) with the disjoint maximum-matching count (56) and the multiplicity table, the same at 1/2/3-year tolerance, and the fraction of pairs where the impaired member ranks higher for nWBV, eTIV, ASF and the age control, each with a Clopper-Pearson interval, a within-pair permutation p-value and a cluster bootstrap over healthy subjects. Also the measured null at tolerance > 0 (where a pure age model can separate, so the null is not 0.5) and unmatched AUCs for contrast. Writes `pair_stats.json` and `pair_table.csv`. |
| `02_demographic_ceiling.py` | The demographics-only sentence: leave-one-out age-and-sex classifier on the 235 CDR-labelled subjects, 4-class accuracy 0.600 and binary 0.643 with bootstrap intervals, balanced accuracy, per-class recall, majority baseline, the in-sample ceiling, and the best single age threshold. |
| `03_model_pair_test.py` | The headline matched-pair statistic on the 138 pairs that survive the export intersection, for the linear arm, the CNN arm, nWBV, eTIV and the age control; the export accounting and CDR-to-class cross-tab; the MR2 contamination check; the same-fold sensitivity; unmatched AUCs; and the within-pair rank agreement between each arm and atrophy. Writes `model_pair_stats.json` and `pair_table_scores.csv`. |
| `04_paired_comparisons.py` | "The model adds nothing beyond atrophy": exact McNemar on the same pairs for linear against nWBV, CNN against nWBV and linear against CNN; conditional accuracy on the pairs where nWBV ranks the wrong member and on the pairs where it ranks the right one; the same split by impaired rating; and the same-fold versus cross-fold split with nWBV as the fold-free control. |
| `05_age_share_and_cohort_composition.py` | Cohort composition (266 non-demented = 119 with documented CDR 0 + 147 never assessed), the correction that 37 CDR-0 subjects are aged 33-59, the share of each score's discrimination that is age and sex (AUC before and after regressing age and sex out), and the same AUCs restricted to subjects aged 60 and over. |

## Inputs, and which of them will not be in the repository

`01` and `02` need one file. `03`, `04` and `05` need two.

1. **`oasis_cross-sectional.csv`** — the OASIS-1 demographic and clinical table, 436 rows for
   416 subjects. Not in this repository. It is the official CSV from the OASIS Brains site
   (data-use request required): https://sites.wustl.edu/oasisbrains/home/oasis-1/ . The copy
   used here was the public mirror
   https://github.com/jddunn/dementia-progression-analysis/blob/master/oasis_cross-sectional.csv
   and its class counts were checked against the official 416-subject / 100-impaired
   description. Pass it as the first argument.

2. **`oasis_subject_scores_kaggle.csv`** — per-subject scores for the 347-subject export.
   Not in this repository and not produced by these scripts. It comes from the four-class
   pipeline: a frozen-encoder linear arm and a from-scratch CNN, subject-level mean of slice
   probabilities, patient-grouped 5-fold partition, seed 20261212. Columns: `subject_id`
   (`OAS1_XXXX`, no session suffix), `class`, `fold`, `n_slices_linear`,
   `p_impaired_linear`, `p_non_demented_linear`, `p_very_mild_linear`, `p_mild_linear`,
   `p_moderate_linear`, and the same five for `cnn`. There is no binary-trained arm:
   `p_impaired` is one minus `p_non_demented` from the four-class model, which is why the
   paper says so wherever a binary number appears. Because `subject_id` carries no session
   suffix, the file cannot represent the 20 MR2 rescan sessions; they are absent from it, and
   `03` checks that rather than assuming it.

## Seeds and resampling

Seed `20261212` for every permutation and bootstrap. Resample counts: `01` uses 5000
permutation draws and 2000 cluster-bootstrap draws; `03` uses 20000 and 20000; `02` uses 5000
bootstrap draws. A bootstrap interval can move in the last digit if the count changes;
nothing else in the output depends on the seed.

## Running

```
python3 01_pair_universe_and_volume_baseline.py oasis_cross-sectional.csv outputs
python3 02_demographic_ceiling.py              oasis_cross-sectional.csv
python3 03_model_pair_test.py                  oasis_cross-sectional.csv oasis_subject_scores_kaggle.csv outputs
python3 04_paired_comparisons.py               oasis_cross-sectional.csv oasis_subject_scores_kaggle.csv
python3 05_age_share_and_cohort_composition.py oasis_cross-sectional.csv oasis_subject_scores_kaggle.csv
```
