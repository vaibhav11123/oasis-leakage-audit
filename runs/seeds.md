# Seeds, folds and resample counts

Every seed in the repository, by experiment. Where a script takes the seed as an
argument, the default is what the run used.

| experiment | quantity | seed | draws / folds |
| --- | --- | --- | --- |
| 01 | every interval, every inflation figure, the provenance records | 20261212 | 2,000 subject-bootstrap draws |
| 01 | McNemar | none | exact binomial |
| 01 | both splits | `make_splits.py` argument, printed with the realised overlap | 5 outer folds |
| 03 | which 65 of the 140 evaluation subjects are targeted | `default_rng(7)` | one draw |
| 03 | readout fits (MLP weights) | 0, 1, 2, averaged | 400 Adam epochs |
| 03 | paired contrasts, control-adjusted movement | `default_rng(11)` | 2,000 pair-bootstrap draws |
| 03 | alternative pairings and alternative targeted sets | 200, 201, 202, 203, 204 | one draw each |
| 03 | sex-label control | 20261212 | one draw |
| 04 | 58-pair paired bootstrap (sigma 4 and 6) | `default_rng(1)` | 2,000 draws, folds fixed |
| 04 | 81-pair paired bootstrap (sigma 4 and 6) | `default_rng(1)` | 2,000 draws, folds fixed |
| 04 | unseen-person AUROC folds | none | `GroupKFold(5)`, groups are subjects, no shuffle |
| 04 | blur grid | none | 0, 4, 6 for the paired tests; 0, 8 for the descriptive endpoints |
| 05 | rule and measure permutations | 5 | 2,000 draws |
| 05 | paired contrasts between the two mixed arms | 11 | 2,000 draws |
| 05 | covariate rule split | 42 | half and half |
| 05 | magnitude probe bootstrap | 0 | 2,000 draws |
| 06 | deranged control, one row per seed | 2000, 2001, 2002, 2003, 2004 | one draw each |
| 06 | MLP readout, PCA | 1000, 0 | - |
| 06 | audit | none | deterministic; one fixed gallery/probe split |
| 07 | shuffled-label control, T1 and T2 arms | 1000 to 1024 | 25 seeds |
| 07 | PCA, MLP | 0, 0 | - |
| 07 | person-level bootstrap in the control | 7 | 5,000 draws |
| 08 | shuffled-label control per ordered scanner pair | 25 seeds, recorded | - |
| 08 | PCA, bootstrap | 0, 7 | 10,000 draws |
| 10 | every permutation and bootstrap | 20261212 | 5,000 permutation and 2,000 cluster draws (01); 20,000 and 20,000 (03); 5,000 (02) |

Two runs have no seed because nothing in them is random: the independence audit (SVD,
percentiles, block means and 1-NN are deterministic) and the ON-Harmony extraction and
registration.
