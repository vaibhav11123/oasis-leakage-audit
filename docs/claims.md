# Claim table, one row per anchor

Generated from `claims/claim_table.csv` by `scripts/render_claims.py`; 292 rows.
Every row is a heading, so `#l01` and `#v05` are stable links to that row. Do not edit
this page: edit the CSV and run `make claims`.

### L01

- **outcome**: accuracy, slice-random split, patient level; written in the three-pager as 83.00%
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients, four CDR classes
- **denominator**: 347 patients
- **estimate**: 0.8300
- **interval**: 0.8040-0.8559, written in the report as 0.804 to 0.856
- **note**: Fresh fit 2026-12-15 in research/linear_converged_20261215: 16x16 grayscale /255, multinomial logistic regression lbfgs C=1.0 tol=1e-4 max_iter=1000, five folds at seed 20261212, mean probability within patient then argmax. All ten folds stopped below the cap with no ConvergenceWarning (n_iter 219 to 294). Supersedes the 200-iteration run linear_fresh_20261215, which truncated every fold: this cell moved 0.8329 to 0.8300. Count computed on 2026-12-18 from the run's retained per-fold probability arrays, bundle sha256 8c7d080b, by averaging each patient's slice probabilities and taking the argmax: it reproduces the stored proportion exactly.
- **source**: linear_converged_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/linear_converged_20261215/results/cells.json
- **paper**: section 1

### L02

- **outcome**: balanced accuracy, slice-random split, patient level; written in the three-pager as 52.79%
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients, four CDR classes
- **denominator**: 347 patients
- **estimate**: 0.5279
- **interval**: 0.3649-0.6930, written in the report as 0.528 and as 0.365 to 0.693
- **note**: Four-class convention, so the 2-patient Moderate class enters at recall 0.5. Interval is wide because that class has two members. Bootstrap 2,000 draws, seed 20261212, patients resampled within class. Moved from 0.5398 at the 200-iteration cap.
- **source**: linear_converged_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/linear_converged_20261215/results/cells.json
- **paper**: section 1

### L03

- **outcome**: accuracy, patient-grouped split, patient level; stated in the submission's benchmark table as 76.66 per cent
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients, four CDR classes
- **denominator**: 347 patients
- **estimate**: 0.7666
- **interval**: 0.7464-0.7867, written in the report as 0.746 to 0.787 and as 76.66% accuracy
- **note**: Exactly 266 of 347 correct, which is the always-non-demented line to four decimals: 259 of 266 non-demented patients and 7 of 58 very-mild ones, zero mild and zero moderate. Unchanged by the cap.
- **source**: linear_converged_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/linear_converged_20261215/results/cells.json
- **paper**: section 1

### L04

- **outcome**: balanced accuracy, patient-grouped split, patient level; stated in the submission's benchmark table as 27.36 per cent
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients, four CDR classes
- **denominator**: 347 patients
- **estimate**: 0.2736
- **interval**: 0.2545-0.2970, written in the report as 0.254 to 0.297 and as 27.36% balanced accuracy
- **note**: Recalls 0.9737 / 0.1207 / 0.0000 / 0.0000 on supports 266 / 58 / 21 / 2. Unchanged by the cap.
- **source**: linear_converged_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/linear_converged_20261215/results/cells.json
- **paper**: section 1

### L05

- **outcome**: accuracy, slice-random split, image level; written in the three-pager as 83.29%
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients, four CDR classes
- **denominator**: 86,437 slices
- **estimate**: 0.8329
- **interval**: 0.8163-0.8506, written in the report as 0.833 and as 0.816 to 0.851
- **note**: Out-of-fold over all 86,437 slices, one prediction per slice per split. Intervals resample patients, not slices. Count computed on 2026-12-18 from the run's retained per-fold probability arrays, bundle sha256 8c7d080b, by averaging each patient's slice probabilities and taking the argmax: it reproduces the stored proportion exactly.
- **source**: linear_converged_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/linear_converged_20261215/results/cells.json
- **paper**: section 1

### L06

- **outcome**: balanced accuracy, slice-random split, image level; written in the three-pager as 54.17%
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients, four CDR classes
- **denominator**: 86,437 slices
- **estimate**: 0.5417
- **interval**: 0.4358-0.6502, written in the report as 0.542 and as 0.436 to 0.650
- **note**: Recalls 0.9636 / 0.3824 / 0.3473 / 0.4734 on supports 67,222 / 13,725 / 5,002 / 488. Interval resamples patients.
- **source**: linear_converged_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/linear_converged_20261215/results/cells.json
- **paper**: section 1

### L07

- **outcome**: accuracy, patient-grouped split, image level; written in the three-pager as 75.46%
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients, four CDR classes
- **denominator**: 86,437 slices
- **estimate**: 0.7546
- **interval**: 0.7357-0.7726, written in the report as 0.736 to 0.773
- **note**: Replaces the delivered aggregate 0.746. Count computed on 2026-12-18 from the run's retained per-fold probability arrays, bundle sha256 8c7d080b, by averaging each patient's slice probabilities and taking the argmax: it reproduces the stored proportion exactly.
- **source**: linear_converged_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/linear_converged_20261215/results/cells.json
- **paper**: section 1

### L08

- **outcome**: balanced accuracy, patient-grouped split, image level; written in the three-pager as 29.97%
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients, four CDR classes
- **denominator**: 86,437 slices
- **estimate**: 0.2997
- **interval**: 0.2813-0.3196, written in the report as 0.300 and as 0.281 to 0.320
- **note**: Recalls 0.9256 / 0.1878 / 0.0856 / 0.0000. Replaces the delivered aggregate 0.306.
- **source**: linear_converged_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/linear_converged_20261215/results/cells.json
- **paper**: section 1

### L09

- **outcome**: McNemar, patient-level correctness, slice-random vs patient-grouped
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients, four CDR classes
- **denominator**: 347 paired patients
- **estimate**: 22 vs 0
- **interval**: p = 4.8e-07
- **note**: 22 patients right only under the leaky split, 0 right only under grouping, exact two-sided binomial. Was 23 vs 0 at the 200-iteration cap.
- **source**: linear_converged_20261215, fresh run
- **checkable here**: no
- **provenance**: path:research/linear_converged_20261215/results/cells.json
- **paper**: section 1

### L10

- **outcome**: accuracy inflation, slice-random minus patient-grouped, patient level
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients, four CDR classes
- **denominator**: 347 patients
- **estimate**: 6.34 points, written in the report as 6.3 points
- **interval**: 4.03-8.93 points (paired bootstrap), written as 4.0 to 8.9
- **note**: L01 - L03, 0.8300 - 0.7666. Paired bootstrap resamples the same patients in both arms. Was 6.63 points at the 200-iteration cap.
- **source**: linear_converged_20261215, fresh run
- **checkable here**: no
- **provenance**: path:research/linear_converged_20261215/results/cells.json
- **paper**: section 1

### L11

- **outcome**: balanced-accuracy inflation, slice-random minus patient-grouped, patient level
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients, four CDR classes
- **denominator**: 347 patients
- **estimate**: 25.43 points, written in the report as 25.4 points
- **interval**: 9.17-41.60 points (paired bootstrap), written as 9.2 to 41.6
- **note**: L02 - L04, 0.5279 - 0.2736. No draw of 2,000 puts either inflation at or below zero. Was 26.62 points at the 200-iteration cap.
- **source**: linear_converged_20261215, fresh run
- **checkable here**: no
- **provenance**: path:research/linear_converged_20261215/results/cells.json
- **paper**: section 1

### T01

- **outcome**: wrong-label adoption, targeted subjects, 1-NN
- **cohort**: Official OASIS-1 release, 205 subjects at CDR 0 or 0.5, 70 matched pairs, 65 targeted
- **denominator**: 65 targeted subjects
- **estimate**: 1.000
- **interval**: none reported
- **note**: Reproduces exactly: 1.000 on the targeted subjects and 0.000 on the untouched.
- **source**: Table 2 re-run: experiments/03 exp2.py and feat.py, unmodified, against the mirror's own volumes, regenerated
- **checkable here**: yes
- **provenance**: archive:table2_oasis_2026-12-12
- **paper**: section 3

### T02

- **outcome**: wrong-label adoption, learned readouts, targeted
- **cohort**: Official OASIS-1 release, 205 subjects at CDR 0 or 0.5, 70 matched pairs, 65 targeted
- **denominator**: 65 targeted subjects
- **estimate**: 0.738-0.985
- **interval**: none reported
- **note**: Reproduces all four readouts to three decimals: 0.7385, 0.7538, 0.8000 and 0.9846 against the quoted 0.738, 0.754, 0.800 and 0.985.
- **source**: Table 2 re-run: experiments/03 exp2.py and feat.py, unmodified, against the mirror's own volumes, regenerated
- **checkable here**: yes
- **provenance**: archive:table2_oasis_2026-12-12
- **paper**: section 3

### T03

- **outcome**: wrong-label adoption, learned readouts, untouched
- **cohort**: Official OASIS-1 release, 205 subjects at CDR 0 or 0.5, 70 matched pairs, 65 targeted
- **denominator**: 75 untouched subjects
- **estimate**: 0.040-0.227
- **interval**: none reported
- **note**: Reproduces all four readouts to three decimals: 0.0400, 0.2000, 0.2133 and 0.2267 against the quoted 0.040, 0.200, 0.213 and 0.227.
- **source**: Table 2 re-run: experiments/03 exp2.py and feat.py, unmodified, against the mirror's own volumes, regenerated
- **checkable here**: yes
- **provenance**: archive:table2_oasis_2026-12-12
- **paper**: section 3

### T04

- **outcome**: control-adjusted movement toward the wrong label (targeted arm)
- **cohort**: Official OASIS-1 release, 205 subjects at CDR 0 or 0.5, 70 matched pairs, 65 targeted
- **denominator**: 70 matched pairs, 65 targeted
- **estimate**: +0.935
- **interval**: +0.901 to +0.963
- **note**: A fresh run gives plus 0.954 with overlapping intervals, which is within noise rather than a contradiction; the row carries the original estimate and is not claimed as reproduced. Settled: the shipped package's results_final.json carries positive_control/mlp/diff = 0.9346 with its interval, which is the +0.935 [+0.901, +0.963] this row states. The rerun's own MLP movement, main/mlp/diff = 0.954, is 0.019 higher and is recorded on N16.
- **source**: wrong_label_transfer_2026-12-12, quoted
- **checkable here**: no
- **provenance**: archive:table2_oasis_2026-12-12
- **paper**: section 3

### C01

- **outcome**: accuracy, slice-random split, subject level, from-scratch CNN
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.8588
- **interval**: 0.8242-0.8963
- **note**: portable claim: slice-random accuracy stays well above the patient-grouped number on every host and device tried, so the leak is not a property of one machine (14 December host (cpu); Kaggle, iitd28 account, CPU (cpu); Kaggle, iitd28 account, T4 x2 (cuda); local Linux box (one core, this repository) (cpu)); observed 0.8588 to 0.8876 across 4 runs. The value in this row is this box's own run, one row of the table, not a result on its own; the table is the source.
- **source**: cnn_refit_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C02

- **outcome**: balanced accuracy, slice-random split, subject level, from-scratch CNN
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.4892
- **interval**: 0.4324-0.6942
- **note**: portable claim: slice-random balanced accuracy stays well above the patient-grouped number on every host and device tried, so the leak is not a property of one machine (14 December host (cpu); Kaggle, iitd28 account, CPU (cpu); Kaggle, iitd28 account, T4 x2 (cuda); local Linux box (one core, this repository) (cpu)); observed 0.4892 to 0.5997 across 4 runs. The value in this row is this box's own run, one row of the table, not a result on its own; the table is the source.
- **source**: cnn_refit_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C03

- **outcome**: accuracy, patient-grouped split, subject level, from-scratch CNN
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.6311
- **interval**: 0.5793-0.6830; written in the report as 63.11 per cent
- **note**: portable claim: patient-grouped accuracy stays far below the slice-random number on every host and device tried, so the drop is not a property of one machine (14 December host (cpu); Kaggle, iitd28 account, CPU (cpu); Kaggle, iitd28 account, T4 x2 (cuda); local Linux box (one core, this repository) (cpu)); observed 0.6311 to 0.6744 across 4 runs. The value in this row is this box's own run, one row of the table, not a result on its own; the table is the source.
- **source**: cnn_refit_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C04

- **outcome**: balanced accuracy, patient-grouped split, subject level, from-scratch CNN
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.3272
- **interval**: 0.2944-0.4584; written in the report as 32.72 per cent
- **note**: portable claim: patient-grouped balanced accuracy stays far below the slice-random number on every host and device tried, so the drop is not a property of one machine (14 December host (cpu); Kaggle, iitd28 account, CPU (cpu); Kaggle, iitd28 account, T4 x2 (cuda); local Linux box (one core, this repository) (cpu)); observed 0.3272 to 0.3336 across 4 runs. The value in this row is this box's own run, one row of the table, not a result on its own; the table is the source.
- **source**: cnn_refit_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C05

- **outcome**: McNemar, subject-level correctness, slice-random vs patient-grouped, CNN
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 paired subjects
- **estimate**: 105 vs 26
- **interval**: p = 1.9e-12
- **note**: portable claim: the McNemar asymmetry holds on every host and device tried, with slice-random-only-right far exceeding grouped-only-right (14 December host (cpu); Kaggle, iitd28 account, CPU (cpu); Kaggle, iitd28 account, T4 x2 (cuda); local Linux box (one core, this repository) (cpu)); observed every run: 84 vs 16; 84 vs 16; 89 vs 14; 105 vs 26 across 4 runs. The value in this row is this box's own run, one row of the table, not a result on its own; the table is the source.
- **source**: cnn_refit_20261215, regenerated
- **checkable here**: no
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C06

- **outcome**: accuracy inflation, CNN
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 22.77 points
- **interval**: n/a (difference of the two cells to four decimals)
- **note**: portable claim: accuracy inflation is large and survives every host and device tried (14 December host (cpu); Kaggle, iitd28 account, CPU (cpu); Kaggle, iitd28 account, T4 x2 (cuda); local Linux box (one core, this repository) (cpu)); observed 19.59 to 22.77 points across 4 runs. The value in this row is this box's own run, one row of the table, not a result on its own; the table is the source.
- **source**: cnn_refit_20261215, regenerated
- **checkable here**: no
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C07

- **outcome**: balanced-accuracy inflation, CNN
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 16.20 points
- **interval**: n/a (difference of the two cells to four decimals)
- **note**: portable claim: balanced-accuracy inflation is large and survives every host and device tried (14 December host (cpu); Kaggle, iitd28 account, CPU (cpu); Kaggle, iitd28 account, T4 x2 (cuda); local Linux box (one core, this repository) (cpu)); observed 16.20 to 26.61 points across 4 runs. The value in this row is this box's own run, one row of the table, not a result on its own; the table is the source.
- **source**: cnn_refit_20261215, regenerated
- **checkable here**: no
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C08

- **outcome**: the sweep design
- **cohort**: from-scratch CNN, reconstruction sweep
- **denominator**: 51 rows (27 distinct settings)
- **estimate**: 51 rows across fold population, seed, aggregation, training budget and capacity; every row reported and none selected
- **note**: Closed. The paper reports no verdict on the rebuild. Read out of results/all_combinations.csv: two constructions are at or above the published 0.282 balanced-accuracy inflation, both at capacity 16-32-64-128 with 3 epochs: mean softmax at 0.2858 with accuracy 0.4495, and mean logits at 0.3418 with accuracy 0.4870, the largest accuracy inflation in the sweep. Both sit at grouped accuracy 0.4323.
- **source**: oasis-rebuild-2026-12-12, results/all_combinations.csv, 51 rows, regenerated
- **checkable here**: no
- **provenance**: archive:oasis-reconstruction-sweep
- **paper**: section 6

### C09

- **outcome**: sign and range of accuracy inflation across the sweep
- **cohort**: from-scratch CNN, reconstruction sweep
- **denominator**: 51 rows (27 distinct settings)
- **estimate**: positive in all 51 rows, +3.2 to +48.7 points; the 51 rows are 27 distinct settings, 21 run once and 6 at five seeds
- **note**: Rebuilt from the rebuild package's 51-row table: accuracy inflation 0.0317 to 0.4870, grouped accuracy 0.4323 to 0.7233, and the single balanced-accuracy inflation at or above the published 0.282 is capacity 16-32-64-128 with mean softmax at 0.2858. Read out of results/all_combinations.csv: two constructions are at or above the published 0.282 balanced-accuracy inflation, both at capacity 16-32-64-128 with 3 epochs: mean softmax at 0.2858 with accuracy 0.4495, and mean logits at 0.3418 with accuracy 0.4870, the largest accuracy inflation in the sweep. Both sit at grouped accuracy 0.4323.
- **source**: oasis-rebuild-2026-12-12, results/all_combinations.csv, 51 rows, regenerated
- **checkable here**: no
- **provenance**: archive:oasis-reconstruction-sweep
- **paper**: section 6

### C10

- **outcome**: best grouped accuracy reached
- **cohort**: from-scratch CNN, reconstruction sweep
- **denominator**: 51 constructions
- **estimate**: grouped accuracy 0.432 to 0.723, never above the published 0.775
- **note**: Rebuilt from the rebuild package's 51-row table: accuracy inflation 0.0317 to 0.4870, grouped accuracy 0.4323 to 0.7233, and the single balanced-accuracy inflation at or above the published 0.282 is capacity 16-32-64-128 with mean softmax at 0.2858. Read out of results/all_combinations.csv: two constructions are at or above the published 0.282 balanced-accuracy inflation, both at capacity 16-32-64-128 with 3 epochs: mean softmax at 0.2858 with accuracy 0.4495, and mean logits at 0.3418 with accuracy 0.4870, the largest accuracy inflation in the sweep. Both sit at grouped accuracy 0.4323.
- **source**: oasis-rebuild-2026-12-12, results/all_combinations.csv, 51 rows, regenerated
- **checkable here**: no
- **provenance**: archive:oasis-reconstruction-sweep
- **paper**: section 6

### C11

- **outcome**: constructions reaching the published balanced-accuracy inflation
- **cohort**: from-scratch CNN, reconstruction sweep
- **denominator**: 51 rows (27 distinct settings)
- **estimate**: two: capacity 16-32-64-128 with mean softmax at +28.6 and with mean logits at +34.2, against the published +28.2 with accuracy +45.0 at the mean-softmax construction and +48.7 at the mean-logits one
- **note**: The earlier wording said exactly one, which was wrong: nothing else had been checked against the bar. Read out of results/all_combinations.csv: two constructions are at or above the published 0.282 balanced-accuracy inflation, both at capacity 16-32-64-128 with 3 epochs: mean softmax at 0.2858 with accuracy 0.4495, 45.0 points, and mean logits at 0.3418 with accuracy 0.4870, the largest accuracy inflation in the sweep. Both sit at grouped accuracy 0.4323.
- **source**: oasis-rebuild-2026-12-12, results/all_combinations.csv, 51 rows, regenerated
- **checkable here**: no
- **provenance**: archive:oasis-reconstruction-sweep
- **paper**: section 6

### C12

- **outcome**: single cells that come close, and never as a pair
- **cohort**: from-scratch CNN, reconstruction sweep
- **denominator**: 51 constructions
- **estimate**: slice-random accuracy 0.772 exactly at two epochs with majority vote; balanced-accuracy inflation +28.6 at four blocks; accuracy inflation +3.2 at two epochs with mean logits
- **note**: Each reproduces one cell; no construction reproduces the pair. Read out of results/all_combinations.csv: two constructions are at or above the published 0.282 balanced-accuracy inflation, both at capacity 16-32-64-128 with 3 epochs: mean softmax at 0.2858 with accuracy 0.4495, and mean logits at 0.3418 with accuracy 0.4870, the largest accuracy inflation in the sweep. Both sit at grouped accuracy 0.4323.
- **source**: oasis-rebuild-2026-12-12, results/all_combinations.csv, 51 rows, regenerated
- **checkable here**: no
- **provenance**: archive:oasis-reconstruction-sweep
- **paper**: section 6

### C13

- **outcome**: what the sweep leaves unrecorded
- **cohort**: from-scratch CNN
- **estimate**: the arm's own code, its torch seed, which manifest its naive folds were drawn on, its convolutional widths, its epoch count, and whether its reported cells came from the same fits as its McNemar
- **note**: Listed as unrecorded in the construction record rather than filled in.
- **source**: CNN reconstruction sweep, 2026-12-12 (not in the delivered files), quoted
- **checkable here**: no
- **provenance**: archive:oasis-reconstruction-sweep
- **paper**: section 6

### C14

- **outcome**: whether the device changes the grouped arm
- **cohort**: the pinned from-scratch CNN, both arms, on one CPU and three GPU runs
- **denominator**: 347 subjects, 22,672 slices, both arms
- **estimate**: there is no cross-device difference to report: the CPU grouped accuracy 0.723342939481268 falls inside a 6.63-point run-to-run range across three GPU runs on identical input and identical initialisation (0.76657, 0.7262247838616714, 0.7002881844380403), so the device is not a variable in this result
- **note**: Run 1, 0.76657 with balanced 0.29215, is log text and no artefact set: /content was lost with the session and its four numbers were read off the log at five decimals. Run 3, 0.7262247838616714 with 0.304252009333679, is log text only as well. The run whose artefacts are in the tree is 0.7002881844380403 with balanced 0.3152061187451387, at research/gpu_cnn_instr_20261213. The CPU cell is research/cnn_instr_20261213. All of them are the same code, the same input hash df8dcfff and the same first losses on all five folds, so the spread is run to run and not device to device.
- **source**: cnn_instr_20261213 and gpu_cnn_instr_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/gpu_cnn_instr_20261213/config.json
- **paper**: section 2

### C15

- **outcome**: the do-nothing line the pinned CNN arms are measured against; stated in the submission's benchmark table as 76.66 per cent accuracy and 25.00 per cent balanced accuracy
- **cohort**: the 347-subject export, 266 non-demented, 58 very mild, 21 mild, 2 moderate
- **denominator**: 347 subjects
- **estimate**: answering non-demented for every subject: 266 of 347, accuracy 0.7665706051873199, balanced accuracy 0.25
- **note**: Written by code/baseline_check.py from manifest/sample.csv and the per-fold slices.npz, so the line is an artefact rather than arithmetic in a note. The random arm scores 267 of 347, one above it, and the grouped arm 251, fifteen below.
- **source**: cnn_instr_20261213, derived
- **checkable here**: yes
- **provenance**: path:research/cnn_instr_20261213/artifacts/baseline.json
- **paper**: section 2

### C16

- **outcome**: whether the arms' difference is a leakage measurement
- **cohort**: the instrumented three-epoch pinned CNN, both devices
- **denominator**: 347 subjects, 22,672 slices
- **estimate**: 267 of 347 correct on the random arm against a do-nothing line of 266, recalls 1.0 / 0.0172 / 0 / 0, balanced accuracy 0.2543 at chance 0.25, and 251 of 347 on the grouped arm: the random arm collapsed to the majority class on both devices, so the arms differ by 4.61 accuracy points of class collapse and not by leakage, and no leakage estimate may be taken from this configuration
- **note**: The collapse is a property of this instrumented three-epoch configuration and not of the work as a whole: the documented-recipe rebuild's random arm sits at balanced accuracy 0.4892 and the published arm's at 0.567, both far above the 0.25 chance line and neither collapsed. The same cells are identical on the CPU and GPU runs, which is why the finding is about the configuration and not about a device. Rows C14 and C15 carry the device comparison and the do-nothing line. Count read from the named artefact on 2026-12-18.
- **source**: cnn_instr_20261213 and gpu_cnn_instr_20261213, derived
- **checkable here**: yes
- **provenance**: path:research/cnn_instr_20261213/artifacts/baseline.json
- **paper**: section 2

### C17

- **outcome**: whether any setting reproduces the published linear cells
- **cohort**: the linear 16x16 arm on the Kaggle export, 86,437 slices, 347 subjects, sixteen settings of C, solver and iteration budget, run as linear_settings_sweep_20261214
- **denominator**: 16 settings, 160 fits, 347 subjects per arm
- **estimate**: 0 of 16 within the 0.005 tolerance; closest C=10 with lbfgs at 200 iterations, slice-random 0.8473 / 0.5766 and patient-grouped 0.7637 / 0.2760, gaps -0.0117, -0.0294, +0.0087 and -0.0010, McNemar 29 vs 0 against 36 vs 0
- **interval**: tolerance 0.005 on each of the four cells
- **note**: The grid was fixed before any fit ran: C in 0.01, 0.1, 1.0 and 10.0; solver lbfgs (multinomial) and liblinear (one-against-rest); iteration budget 200 and 1000. A hit was all four cells within 0.005 of 0.859 / 0.606 and 0.755 / 0.277 with the McNemar exactly 36 vs 0. Nothing on the grid lands, and nothing comes within 0.01 on all four cells, so the published linear cell is not reproduced by any of the sixteen settings and is not underdetermined by this grid. Count read from the named artefact on 2026-12-18.
- **source**: linear_settings_sweep_20261214, regenerated
- **checkable here**: yes
- **provenance**: path:research/linear_settings_sweep_20261214/results/sweep_cells.json
- **paper**: section 2

### C18

- **outcome**: how close the accuracy figure alone comes at the strongest regularisation
- **cohort**: the linear 16x16 arm on the Kaggle export, 86,437 slices, 347 subjects, sixteen settings of C, solver and iteration budget
- **denominator**: 347 subjects, both arms
- **estimate**: C=10 with lbfgs at 1000 iterations gives 0.8559 slice-random accuracy, inside the 0.005 tolerance of 0.859, while its balanced accuracy is 0.7178 against 0.606
- **interval**: tolerance 0.005
- **note**: The accuracy figure alone is nearly reachable and the pair is not, which is what says the published cell is not a point on this family.
- **source**: linear_settings_sweep_20261214, regenerated
- **checkable here**: yes
- **provenance**: path:research/linear_settings_sweep_20261214/results/sweep_cells.json
- **paper**: section 2

### C19

- **outcome**: whether the leak's direction holds across the grid
- **cohort**: the linear 16x16 arm on the Kaggle export, 86,437 slices, 347 subjects, sixteen settings of C, solver and iteration budget
- **denominator**: 16 settings
- **estimate**: accuracy inflation 0.00 to +8.93 points; 0.00 at the two weakest settings, C=0.01 with liblinear, where both arms collapse to a single predictor, and +8.93 at C=10 with lbfgs at 1000; never negative across the 16
- **note**: No setting on the grid produces a cancellation.
- **source**: linear_settings_sweep_20261214, regenerated
- **checkable here**: yes
- **provenance**: path:research/linear_settings_sweep_20261214/results/sweep_cells.json
- **paper**: section 2

### C20

- **outcome**: accuracy, slice-random split, subject level, from-scratch CNN, 14 December host (cpu)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.8703
- **note**: one run's own value from the table; the paper quotes it with the host and device named, and the range across runs is what it claims
- **source**: dec14-host, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C21

- **outcome**: balanced_accuracy, slice-random split, subject level, from-scratch CNN, 14 December host (cpu)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.5140
- **note**: one run's own value from the table; the paper quotes it with the host and device named, and the range across runs is what it claims
- **source**: dec14-host, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C22

- **outcome**: accuracy, patient-grouped split, subject level, from-scratch CNN, 14 December host (cpu)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.6744
- **note**: one run's own value from the table; the paper quotes it with the host and device named, and the range across runs is what it claims
- **source**: dec14-host, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C23

- **outcome**: balanced_accuracy, patient-grouped split, subject level, from-scratch CNN, 14 December host (cpu)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.3312
- **note**: one run's own value from the table; the paper quotes it with the host and device named, and the range across runs is what it claims
- **source**: dec14-host, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C24

- **outcome**: accuracy and balanced-accuracy inflation, 14 December host (cpu)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 19.59 / 18.28 points
- **note**: one run's own gaps from the table
- **source**: dec14-host, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C25

- **outcome**: McNemar counts, 14 December host (cpu)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 84 vs 16
- **note**: one run's own paired counts from the table
- **source**: dec14-host, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C26

- **outcome**: accuracy, slice-random split, subject level, from-scratch CNN, Kaggle, iitd28 account, CPU (cpu)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.8703
- **note**: one run's own value from the table; the paper quotes it with the host and device named, and the range across runs is what it claims
- **source**: kaggle-cpu-20261215, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C27

- **outcome**: balanced_accuracy, slice-random split, subject level, from-scratch CNN, Kaggle, iitd28 account, CPU (cpu)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.5140
- **note**: one run's own value from the table; the paper quotes it with the host and device named, and the range across runs is what it claims
- **source**: kaggle-cpu-20261215, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C28

- **outcome**: accuracy, patient-grouped split, subject level, from-scratch CNN, Kaggle, iitd28 account, CPU (cpu)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.6744
- **note**: one run's own value from the table; the paper quotes it with the host and device named, and the range across runs is what it claims
- **source**: kaggle-cpu-20261215, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C29

- **outcome**: balanced_accuracy, patient-grouped split, subject level, from-scratch CNN, Kaggle, iitd28 account, CPU (cpu)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.3312
- **note**: one run's own value from the table; the paper quotes it with the host and device named, and the range across runs is what it claims
- **source**: kaggle-cpu-20261215, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C30

- **outcome**: accuracy and balanced-accuracy inflation, Kaggle, iitd28 account, CPU (cpu)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 19.59 / 18.28 points
- **note**: one run's own gaps from the table
- **source**: kaggle-cpu-20261215, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C31

- **outcome**: McNemar counts, Kaggle, iitd28 account, CPU (cpu)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 84 vs 16
- **note**: one run's own paired counts from the table
- **source**: kaggle-cpu-20261215, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C32

- **outcome**: accuracy, slice-random split, subject level, from-scratch CNN, Kaggle, iitd28 account, T4 x2 (cuda)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.8876
- **note**: one run's own value from the table; the paper quotes it with the host and device named, and the range across runs is what it claims
- **source**: kaggle-cuda-20261215, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C33

- **outcome**: balanced_accuracy, slice-random split, subject level, from-scratch CNN, Kaggle, iitd28 account, T4 x2 (cuda)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.5997
- **note**: one run's own value from the table; the paper quotes it with the host and device named, and the range across runs is what it claims
- **source**: kaggle-cuda-20261215, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C34

- **outcome**: accuracy, patient-grouped split, subject level, from-scratch CNN, Kaggle, iitd28 account, T4 x2 (cuda)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.6715
- **note**: one run's own value from the table; the paper quotes it with the host and device named, and the range across runs is what it claims
- **source**: kaggle-cuda-20261215, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C35

- **outcome**: balanced_accuracy, patient-grouped split, subject level, from-scratch CNN, Kaggle, iitd28 account, T4 x2 (cuda)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.3336
- **note**: one run's own value from the table; the paper quotes it with the host and device named, and the range across runs is what it claims
- **source**: kaggle-cuda-20261215, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C36

- **outcome**: accuracy and balanced-accuracy inflation, Kaggle, iitd28 account, T4 x2 (cuda)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 21.61 / 26.61 points
- **note**: one run's own gaps from the table
- **source**: kaggle-cuda-20261215, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### C37

- **outcome**: McNemar counts, Kaggle, iitd28 account, T4 x2 (cuda)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 89 vs 14
- **note**: one run's own paired counts from the table
- **source**: kaggle-cuda-20261215, run-table
- **checkable here**: yes
- **provenance**: path:research/cnn_refit_20261215/run_table.json
- **paper**: section 1

### P01

- **outcome**: support behind each slice position
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects
- **estimate**: 61 positions, 1,417 slices and 347 subjects at every position
- **note**: Every position carries the same number of slices and the same subjects, so no position in this table rests on a handful of subjects. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/slice_position.json
- **paper**: section 7

### P02

- **outcome**: slice accuracy by position, image-level split
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 1,417 slices per position
- **estimate**: 0.787 to 0.877, lowest at 160, highest at 121
- **note**: Range over the 61 positions.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/slice_position.json
- **paper**: section 7

### P03

- **outcome**: slice accuracy by position, patient-grouped
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 1,417 slices per position
- **estimate**: 0.714 to 0.773, written in the report as 71.4% to 77.3% (and earlier as 0.714 to 0.774), lowest at 103, highest at 151
- **note**: Range over the 61 positions.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/slice_position.json
- **paper**: section 7

### P04

- **outcome**: paired difference in subject accuracy restricted to one position
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects
- **estimate**: +0.055 at 160 to +0.147 at 120
- **interval**: At 160: [+0.0316, +0.0836]; smallest lower bound +0.0288 at 158
- **note**: Mean-of-softmax subject decisions for each split; image-random minus grouped with 2,000 paired subject-bootstrap draws, seed 20261212. Replaces the earlier +0.050 to +0.142 from the earlier position analysis.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:results/slice_position.csv
- **paper**: section 7

### P05

- **outcome**: positions whose paired difference interval excludes zero
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 61 positions
- **estimate**: 61 of 61
- **note**: Subject bootstrap, 2,000 draws, seed 20261212. No band of the volume is free of the gap.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/slice_position.json
- **paper**: section 7

### P06

- **outcome**: subject accuracy from a single position, image-level split
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects per position
- **estimate**: 0.775 to 0.882, lowest at 160, highest at 121
- **note**: Decision taken from that position alone.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/slice_position.json
- **paper**: section 7

### P07

- **outcome**: subject accuracy from a single position, patient-grouped
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects per position
- **estimate**: 0.709 to 0.770, lowest at 104, highest at 150
- **note**: Decision taken from that position alone.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/slice_position.json
- **paper**: section 7

### P08

- **outcome**: positions matching the full grouped decision
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 61 positions
- **estimate**: 14 of 61 reach or exceed 0.755
- **note**: 0.755 is the grouped decision averaged over all 61 positions; a single position equals it at 14 of 61. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/slice_position.json
- **paper**: section 7

### P09

- **outcome**: subject accuracy from band 100-107 alone, both splits
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects
- **estimate**: 0.821 image-level, 0.718 grouped, 0.518 balanced image-level, 0.297 balanced grouped
- **note**: Band 100-107: the subject decision recomputed from those positions only.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:results/slice_position_bands.csv
- **paper**: section 7

### P10

- **outcome**: subject accuracy from band 108-114 alone, both splits
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects
- **estimate**: 0.856 image-level, 0.741 grouped, 0.593 balanced image-level, 0.286 balanced grouped
- **note**: Band 108-114: the subject decision recomputed from those positions only.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:results/slice_position_bands.csv
- **paper**: section 7

### P11

- **outcome**: subject accuracy from band 115-122 alone, both splits
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects
- **estimate**: 0.867 image-level, 0.732 grouped, 0.645 balanced image-level, 0.294 balanced grouped
- **note**: Band 115-122: the subject decision recomputed from those positions only.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:results/slice_position_bands.csv
- **paper**: section 7

### P12

- **outcome**: subject accuracy from band 123-129 alone, both splits
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects
- **estimate**: 0.873 image-level, 0.749 grouped, 0.655 balanced image-level, 0.324 balanced grouped
- **note**: Band 123-129: the subject decision recomputed from those positions only.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:results/slice_position_bands.csv
- **paper**: section 7

### P13

- **outcome**: subject accuracy from band 130-137 alone, both splits
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects
- **estimate**: 0.844 image-level, 0.755 grouped, 0.729 balanced image-level, 0.309 balanced grouped
- **note**: Band 130-137: the subject decision recomputed from those positions only.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:results/slice_position_bands.csv
- **paper**: section 7

### P14

- **outcome**: subject accuracy from band 138-145 alone, both splits
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects
- **estimate**: 0.847 image-level, 0.741 grouped, 0.704 balanced image-level, 0.286 balanced grouped
- **note**: Band 138-145: the subject decision recomputed from those positions only.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:results/slice_position_bands.csv
- **paper**: section 7

### P15

- **outcome**: subject accuracy from band 146-152 alone, both splits
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects
- **estimate**: 0.850 image-level, 0.767 grouped, 0.694 balanced image-level, 0.327 balanced grouped
- **note**: Band 146-152: the subject decision recomputed from those positions only.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:results/slice_position_bands.csv
- **paper**: section 7

### P16

- **outcome**: subject accuracy from band 153-160 alone, both splits
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects
- **estimate**: 0.824 image-level, 0.749 grouped, 0.526 balanced image-level, 0.296 balanced grouped
- **note**: Band 153-160: the subject decision recomputed from those positions only.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:results/slice_position_bands.csv
- **paper**: section 7

### P17

- **outcome**: leave-one-position-out change in the subject decision margin
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects
- **estimate**: 0.0015 image-level, 0.0011 grouped, median 0.0003
- **note**: Maximum absolute change over the 61 positions when that position is removed from the subject average. A sensitivity of the delivered decisions, not a saliency map.
- **source**: slice_position_2026-12-13, regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/slice_position.json
- **paper**: section 7

### P18

- **outcome**: native slice placement under declared midpoint mapping
- **cohort**: 40 panel subjects
- **denominator**: 40 subjects
- **estimate**: median mask bounds j 43 to 214; export 115 to 152 maps to median j 111 to 148, 0.41 to 0.63 of the masked extent; nearest band edges eight native indices apart
- **note**: Masked extent; the midpoint mapping does not test ventricular position.
- **source**: bands_native_summary.json, regenerated
- **checkable here**: yes
- **provenance**: path:experiments/21_reconstructions/out/bands_native_summary.json
- **paper**: section 7

### P19

- **outcome**: reported tie spread
- **cohort**: research-map export/native alignment
- **estimate**: 30 to 35 indices
- **note**: Separate from the anatomy run; reported in the living research map.
- **source**: research map, page 44, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:research map export-to-native alignment, page 44; the research map is in the repository at research/research-map-20261213.pdf, superseded by the write-up wherever the two disagree, and is not counted as an artefact because it is the document the claims were drafted in; the page number locates it there [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 7

### P20

- **outcome**: export slice index against native slice index
- **cohort**: six subjects with native OASIS-1 volumes: OAS1_0002, 0010, 0011, 0020, 0030, 0041
- **denominator**: 6 subjects at indices 100, 130 and 145
- **estimate**: best match at the same index, normalised cross-correlation 0.987 to 0.992, neighbouring indices worse
- **note**: Independent reconstruction from the Kaggle export and the WUSTL open directory, not a rerun of repository code. The offset on the slice axis is zero.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:AFIDs anatomy run 2026-12-13; needs the gated native OASIS-1 volumes the index comparison was made on, which the delivery does not include [artefact exists, not reached: the native OASIS-1 volumes are gated]
- **paper**: section 7

### P21

- **outcome**: export series token against native series
- **cohort**: the same six subjects
- **estimate**: mpr-1 through mpr-4 each match the native series of the same name at 0.988 to 0.989
- **note**: The series tokens in the filenames are not shuffled.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:AFIDs anatomy run 2026-12-13; needs the gated native OASIS-1 volumes the series tokens were matched against, which the delivery does not include [artefact exists, not reached: the native OASIS-1 volumes are gated]
- **paper**: section 7

### P22

- **outcome**: landmark disagreement, rater against expert
- **cohort**: 115 annotation sets in matching frames across 30 subjects
- **denominator**: 85 pairs
- **estimate**: median 0.73 mm, 90th percentile 1.87 mm
- **note**: Matched frames only: the 23 files in a different frame are excluded from the disagreement and counted in P24.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:AFIDs anatomy run 2026-12-13; with the same rule, the in-frame pairs number 82 rather than 85 and the pooled rater-against-expert disagreement is median 0.758 mm with a 90th percentile of 2.075 over 2,457 landmark distances, against the row's 0.73 and 1.87. That is close enough to be the same measurement and not close enough to promote, so the row stays unverified and the attempt is recorded in outputs/frame_split.json [artefact reached, does not reproduce]
- **paper**: section 7

### P23

- **outcome**: landmark disagreement by structure
- **cohort**: 115 annotation sets in matching frames across 30 subjects
- **estimate**: commissures 0.32 mm; frontal horn 0.72 to 0.76; temporal horn 0.7 to 1.2; indusium griseum 1.4 to 1.6
- **note**: The commissures are the tightest structures and the indusium griseum the worst.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: path:research/anatomy_afids_20261213/delivered/afids_landmark_spread.csv
- **paper**: section 7

### P24

- **outcome**: files not in their subject's ground-truth frame
- **cohort**: the 138 released annotation files
- **denominator**: 138 files
- **estimate**: 23 files, 17 per cent; 1.1 to 1.9 mm once the rigid transform is applied
- **note**: The rigid transforms reach 6 degrees of rotation and 34 mm of translation. Taken at face value the misplaced files put every landmark out by centimetres.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:AFIDs anatomy run 2026-12-13; the 138 files were fetched and the frame split was attempted on 2026-12-13 with a stated comparability rule (case-insensitive labels, files under 8 matched labels excluded, proper-rotation Kabsch per file, out of frame meaning over 5 mm or 2 degrees with a residual under 3 mm). The transforms it finds match the row's description exactly in character, up to 6.3 degrees and 34.7 mm with 1.11 to 2.30 mm of residual, but the count is 14 of 96 comparable files rather than 23 of 138, so the split does not reproduce and the row stays unverified. The script and its output are in research/anatomy_afids_20261213/frame_split.py and outputs/frame_split.json [artefact reached, frame split does not reproduce]
- **paper**: section 7

### P25

- **outcome**: annotation-to-volume transform
- **cohort**: the released fcsv coordinates against the OASIS ANALYZE grid
- **estimate**: absent: the coordinates fall outside the grid on two axes
- **note**: The release was made on scanner geometry the distribution does not carry. The OpenNeuro mirror is deleted as a duplicate, the git-annex objects were never published to a remote, and the ANALYZE headers carry no scanner origin.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:AFIDs anatomy run 2026-12-13; the fcsv coordinates were fetched and carry no header, and the ANALYZE headers the claim is about live with the gated volumes [artefact exists, not reached: the volumes are gated]
- **paper**: section 7

### P26

- **outcome**: ventricular landmark position relative to the anterior commissure
- **cohort**: 27 annotated subjects in the export
- **denominator**: 27 subjects
- **estimate**: frontal horn 25.6 mm, SD 3.2; left side 26.1 mm, SD 2.8; temporal horn SD 2.4 to 3.2
- **note**: Anatomy is the tight term in the comparison on the anatomical page.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: path:research/anatomy_afids_20261213/delivered/afids_landmark_spread.csv
- **paper**: section 7

### P27

- **outcome**: AC-PC distance
- **cohort**: 27 annotated subjects in the export
- **denominator**: 30 subjects
- **estimate**: 26.4 mm, SD 1.4
- **note**: The sanity check that the annotation coordinates are millimetres. Recomputed from the public AFIDs-OASIS release, committed at research/anatomy_afids_20261213/afids_release with a sha256 manifest: the three-dimensional AC-PC distance over all 30 ground-truth files is 26.396 mm with SD 1.408, which is this row's 26.4 and 1.4. Over the 27 subjects in the export it is 26.238 with SD 1.339, and an axial-only distance gives 25.586, so the row's numbers are the 30-subject 3D definition and its old denominator of 27 was the export subset. The estimate is unchanged; the denominator now reads 30.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: path:research/anatomy_afids_20261213/outputs/acpc.json
- **paper**: section 7

### P28

- **outcome**: head placement within the stored slice axis
- **cohort**: 327 subjects with a complete 61-slice mpr-1 series
- **denominator**: 327 subjects
- **estimate**: SD 14.4 indices, full range 66; 58 per cent 9 or more indices from the cohort mean, 26 per cent 18 or more
- **note**: Measured by aligning each subject's head cross-section profile to the cohort mean profile.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: path:research/anatomy_afids_20261213/delivered/head_placement_shift.csv
- **paper**: section 7

### P29

- **outcome**: placement shift against the head centre index from the native volume
- **cohort**: 38 subjects with both the export and a native volume
- **denominator**: 38 subjects
- **estimate**: r 0.917
- **note**: Validates the profile measure against the volumes rather than against itself.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:AFIDs anatomy run 2026-12-13; needs the native head-centre index for the 38 subjects, which was never delivered [artefact exists, not reached: the native OASIS-1 volumes are gated]
- **paper**: section 7

### P30

- **outcome**: band width
- **cohort**: the eight position bands of results/slice_position_bands.csv
- **denominator**: 8 bands
- **estimate**: 7 to 8 positions: 8, 7, 8, 7, 8, 8, 7, 8
- **note**: The tree's own band definition, the one the anatomical page measures the placement spread against.
- **source**: regenerated
- **checkable here**: yes
- **provenance**: path:results/slice_position_bands.csv
- **paper**: section 7

### P31

- **outcome**: band width in standard deviations of the placement spread
- **cohort**: the placement spread against the two band widths
- **estimate**: 18 indices is 1.25 SD; 8 indices is 1.8 SD; 14.7 with the anatomical term added in quadrature
- **note**: The 18-index band is the reading's own width as relayed on 2026-12-13 and is not defined in this tree; the tree's bands are 7 to 8 positions wide, so the comparison strengthens on P30. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: anatomy_afids_20261213, derived
- **checkable here**: no
- **provenance**: path:research/anatomy_afids_20261213/outputs/anatomy_summary.json
- **paper**: section 7

### P32

- **outcome**: cohort mean placement
- **cohort**: 327 subjects with a complete 61-slice mpr-1 series
- **estimate**: standard error 0.8 indices; index 132 sits 3.5 indices above the mean head centre
- **note**: The mean is well determined and the peak sits where the ventricles are on average. That is a cohort statement, not a per-subject one.
- **source**: anatomy_afids_20261213, derived
- **checkable here**: no
- **provenance**: no artefact in repo:AFIDs anatomy run 2026-12-13; the standard error reproduces from the delivered placement file, but the 3.5-index offset needs the mean head centre, which no delivered file carries [artefact exists, not reached: the AFIDs release is public and was not fetched]
- **paper**: section 7

### P33

- **outcome**: placement spread in the annotated set
- **cohort**: 22 of the 27 annotated subjects with a complete series, against the other 305
- **denominator**: 22 of 27 annotated, 305 others
- **estimate**: SD 14.5 against 14.3; mean placement 5 indices lower
- **note**: The annotated set is representative on the spread. The lower mean placement does not touch the spread.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: path:research/anatomy_afids_20261213/outputs/anatomy_summary.json
- **paper**: section 7

### P34

- **outcome**: placement shift against head size
- **cohort**: 38 subjects with both the export and a native volume
- **denominator**: 38 subjects
- **estimate**: r 0.03 against the head's superior-inferior extent
- **note**: The spread is not a scaling artefact.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:AFIDs anatomy run 2026-12-13; needs the native superior-inferior extent for the 38 subjects, which was never delivered [artefact exists, not reached: the native OASIS-1 volumes are gated]
- **paper**: section 7

### P35

- **outcome**: index direction along the slice axis
- **cohort**: native axial slices of one subject
- **estimate**: index 60 shows the skull base and orbits, index 230 the vertex
- **note**: The direction is verified rather than assumed: increasing index is superior.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:AFIDs anatomy run 2026-12-13; needs the native axial slices the index direction was checked on, which are gated [artefact exists, not reached: the native OASIS-1 volumes are gated]
- **paper**: section 7

### P36

- **outcome**: 30 to 35 indices in standard deviations
- **cohort**: P19's quoted spread against the placement spread
- **estimate**: about two standard deviations of a 14.4-index spread
- **note**: Explains the quoted figure and keeps its quoted provenance instead of making it a third unexplained number.
- **source**: anatomy_afids_20261213, derived
- **checkable here**: no
- **provenance**: path:research/anatomy_afids_20261213/delivered/head_placement_shift.csv
- **paper**: section 7

### P37

- **outcome**: subjects without a complete 61-slice mpr-1 series
- **cohort**: 347 subjects
- **denominator**: 347 subjects
- **estimate**: 20 subjects lack a complete 61-slice mpr-1 series, and 5 of the 20 are among the 27 annotated subjects, which is why the placement measurement covers 22 of the 27
- **note**: Corrected 2026-12-13 against the delivered placement file, which contradicts the earlier 'none of them annotated': OAS1_0101, 0117, 0145, 0239 and 0249 are absent from the 327-row file. P33 already said 22 of the 27 have a complete series. The export carries four MPRAGE series and participants.tsv names the session, not the series, so the annotation-to-slice chain keeps one unidentified link. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: path:research/anatomy_afids_20261213/outputs/anatomy_summary.json
- **paper**: section 7

### P38

- **outcome**: overlap and export labels
- **cohort**: the 30 AFIDs-OASIS30 subjects against the export
- **denominator**: 30 subjects
- **estimate**: 27 of 30 in the export; one of the 27 labelled Very mild Dementia against MMSE 30 for all 30
- **note**: Three of the 30 are absent from the export. The single class contrast inside the annotated set is that one subject, which is why the class comparison was never the point.
- **source**: anatomy_afids_20261213, quoted
- **checkable here**: no
- **provenance**: path:research/anatomy_afids_20261213/delivered/afids_overlap.csv
- **paper**: section 7

### P39

- **outcome**: mean paired difference in subject accuracy over the 61 positions
- **cohort**: the delivered per-slice export, 86,437 slices per split in 1,417 series of 61
- **denominator**: 347 subjects
- **estimate**: +0.101
- **note**: The mean of the 61 per-position paired differences in results/slice_position.csv, the same column P04 gives the range of (+0.055 at 160 to +0.147 at 120) and P05 counts the intervals of. No cell of the file holds the mean, so this row summarises that column rather than quoting a stored value. The task 2 position canvas prints it.
- **source**: slice_position_2026-12-13, derived
- **checkable here**: yes
- **provenance**: path:results/slice_position.csv
- **paper**: section 7

### M01

- **outcome**: image-level cells, linear arm
- **cohort**: the Kaggle export, 347 subjects
- **estimate**: 0.846 [0.818, 0.874] and 0.645 [0.571, 0.714] leaky; 0.746 [0.708, 0.784] and 0.306 [0.287, 0.422] grouped
- **note**: From the research map; the record prints these beside its four subject-level cells.
- **source**: research map, generation 32, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:research map generation 32; the research map is in the repository as the working record at research/research-map-20261213.pdf, revision 01M9KPEBCM1GNTYPBK1VCBXJ6B, superseded by the write-up wherever the two disagree, and it is not counted as an artefact because it is the document the claims were drafted in rather than a record of the run that produced them [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 1

### M02

- **outcome**: constant baselines
- **cohort**: the Kaggle export
- **estimate**: 0.778 at image level, 0.767 at subject level
- **note**: The number that makes the CNN grouped cell honest; absent from earlier versions of the record.
- **source**: research map, generation 32, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:research map generation 32; the research map is in the repository as the working record at research/research-map-20261213.pdf, revision 01M9KPEBCM1GNTYPBK1VCBXJ6B, superseded by the write-up wherever the two disagree, and it is not counted as an artefact because it is the document the claims were drafted in rather than a record of the run that produced them [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 1

### M03

- **outcome**: balanced-accuracy upper bounds, grouped cells
- **cohort**: the Kaggle export
- **estimate**: 0.380 and 0.402
- **note**: The map does not resample within class; this record does, after the correction in 7c92906, and C04 records it. The map should adopt the narrower bounds rather than the record widening.
- **source**: research map, generation 32, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:research map generation 32; the research map is in the repository as the working record at research/research-map-20261213.pdf, revision 01M9KPEBCM1GNTYPBK1VCBXJ6B, superseded by the write-up wherever the two disagree, and it is not counted as an artefact because it is the document the claims were drafted in rather than a record of the run that produced them [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 1

### M04

- **outcome**: slice accuracy peak by position decile
- **cohort**: the Kaggle export, 61 positions
- **estimate**: 0.871 [0.840, 0.898] at 0.30 to 0.40 of the volume
- **note**: Research map E5. This record recomputes the same quantity from the delivered export at 0.872 [0.834, 0.895] for the same decile, and reports all 61 positions as well.
- **source**: research map, generation 32, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:research map generation 32; the research map is in the repository as the working record at research/research-map-20261213.pdf, revision 01M9KPEBCM1GNTYPBK1VCBXJ6B, superseded by the write-up wherever the two disagree, and it is not counted as an artefact because it is the document the claims were drafted in rather than a record of the run that produced them [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 7

### M05

- **outcome**: slice accuracy at the ends and the between-split gap by decile
- **cohort**: the Kaggle export, 61 positions
- **estimate**: 0.812 and 0.813 at the ends, gap 0.064 to 0.127
- **note**: Research map E5. Recomputed here at 0.811 and 0.818 with a gap of 0.066 to 0.131.
- **source**: research map, generation 32, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:research map generation 32; the research map is in the repository as the working record at research/research-map-20261213.pdf, revision 01M9KPEBCM1GNTYPBK1VCBXJ6B, superseded by the write-up wherever the two disagree, and it is not counted as an artefact because it is the document the claims were drafted in rather than a record of the run that produced them [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 7

### M06

- **outcome**: attribution mass by position decile
- **cohort**: the Kaggle export, 61 positions
- **estimate**: 0.089 to 0.108, zero empty slices
- **note**: Research map E5, by logit contribution, exact for a linear model. Flat mass is the result.
- **source**: research map, generation 32, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:research map generation 32; the research map is in the repository as the working record at research/research-map-20261213.pdf, revision 01M9KPEBCM1GNTYPBK1VCBXJ6B, superseded by the write-up wherever the two disagree, and it is not counted as an artefact because it is the document the claims were drafted in rather than a record of the run that produced them [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 7

### M07

- **outcome**: head geometry predicting class
- **cohort**: the Kaggle export, 347 subjects
- **estimate**: 0.35 to 0.42 balanced against 0.25 chance, split difference 0.004; background fraction 0.594, 0.633, 0.645, 0.667; mask area 0.382, 0.329, 0.336, 0.274; head height 0.957 to 0.982
- **note**: Research map task 3. The earlier record wrongly said head position was untested; this row is the correction.
- **source**: research map, generation 32, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:research map generation 32; the research map is in the repository as the working record at research/research-map-20261213.pdf, revision 01M9KPEBCM1GNTYPBK1VCBXJ6B, superseded by the write-up wherever the two disagree, and it is not counted as an artefact because it is the document the claims were drafted in rather than a record of the run that produced them [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 7

### M08

- **outcome**: inflation with and without brain masking
- **cohort**: the Kaggle export, 347 subjects
- **estimate**: 0.138 unmasked, 0.133 masked; grouped 0.582 plain and 0.370 balanced unmasked, 0.597 and 0.364 masked; slice-random 0.720 and 0.830 unmasked, 0.729 and 0.709 masked
- **note**: Research map task 3, image probe. A different experiment from this record's brain-interior equivalence arm, which is reported beside it.
- **source**: research map, generation 32, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:research map generation 32; the research map is in the repository as the working record at research/research-map-20261213.pdf, revision 01M9KPEBCM1GNTYPBK1VCBXJ6B, superseded by the write-up wherever the two disagree, and it is not counted as an artefact because it is the document the claims were drafted in rather than a record of the run that produced them [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 7

### M09

- **outcome**: border probe
- **cohort**: the Kaggle export, 347 subjects
- **estimate**: 0.30 to 0.32 balanced and 0.46 to 0.53 plain on a clean split; leaky gain 0.315 to 0.625
- **note**: Research map task 3. Read as identity exploitation rather than a class shortcut; the earlier record wrongly said borders had no dedicated probe.
- **source**: research map, generation 32, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:research map generation 32; the research map is in the repository as the working record at research/research-map-20261213.pdf, revision 01M9KPEBCM1GNTYPBK1VCBXJ6B, superseded by the write-up wherever the two disagree, and it is not counted as an artefact because it is the document the claims were drafted in rather than a record of the run that produced them [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 7

### M10

- **outcome**: clean negatives from filename metadata
- **cohort**: the Kaggle export, 347 subjects
- **estimate**: JPEG size p 0.49 and 0.60; slice, acquisition and session 0.222 at p 0.65
- **note**: Research map task 3. The filenames carry no class shortcut.
- **source**: research map, generation 32, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:research map generation 32; the research map is in the repository as the working record at research/research-map-20261213.pdf, revision 01M9KPEBCM1GNTYPBK1VCBXJ6B, superseded by the write-up wherever the two disagree, and it is not counted as an artefact because it is the document the claims were drafted in rather than a record of the run that produced them [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 7

### V01

- **outcome**: control-subtracted wrong-label transfer, full-frame logistic readout, baseline and after Gaussian smoothing at sigma 8
- **cohort**: Official OASIS-1 release, 205 subjects at CDR 0 or 0.5, 70 matched pairs, 65 targeted
- **denominator**: fixed representation
- **estimate**: 0.946 to 0.411
- **interval**: none reported
- **note**: 0.343 appears in no delivered file except inside an unrelated interval; 0.411 is the endpoint with a record behind it. Earlier drafts carried 0.947 to 0.343. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: smoothing_crossover_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/smoothing_crossover_20261213/outputs/claim_rows.json
- **paper**: section 4-5

### V02

- **outcome**: unseen-person AUC, smoothed against baseline
- **cohort**: Official OASIS-1 release, 205 subjects at CDR 0 or 0.5, 70 matched pairs, 65 targeted
- **denominator**: held-out people
- **estimate**: 0.830 vs 0.834
- **interval**: none reported
- **note**: Utility preserved while the cue is cut.
- **source**: smoothing_crossover_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/smoothing_crossover_20261213/outputs/claim_rows.json
- **paper**: section 4-5

### V03

- **outcome**: unseen-person AUROC cost of Gaussian smoothing at sigma 4
- **cohort**: Official OASIS-1 release, fixed representation, paired pre-registered test
- **denominator**: 58 pairs
- **estimate**: minus 0.064 and minus 0.066
- **interval**: both intervals exclude zero
- **note**: Two folds. A detected cost, so moderate smoothing is a tradeoff rather than a repair.
- **source**: smoothing_crossover_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/smoothing_crossover_20261213/outputs/claim_rows.json
- **paper**: section 4-5

### V04

- **outcome**: transfer fall and unseen-person AUROC cost at sigma 6
- **cohort**: Official OASIS-1 release, fixed representation, paired pre-registered test
- **denominator**: 58 pairs
- **estimate**: transfer 0.336 and 0.446; AUROC minus 0.02 and minus 0.00
- **interval**: transfer intervals clear 0.20; AUROC upper bounds plus 0.026 and plus 0.060 against a 0.02 tolerance
- **note**: The 0.02 tolerance was not testable at 58 pairs, so the cost is a bounded absence within about 0.06, not zero.
- **source**: smoothing_crossover_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/smoothing_crossover_20261213/outputs/claim_rows.json
- **paper**: section 4-5

### V05

- **outcome**: brain-interior smoothing: transfer fall and AUROC cost at sigma 6
- **cohort**: 81 pairs, 162 evaluation subjects, positive class CDR 0.5 or worse
- **denominator**: 81 pairs
- **estimate**: transfer 0.950 to 0.495, difference minus 0.455; AUROC 0.758 to 0.747, difference minus 0.0111
- **interval**: minus 0.534 to minus 0.386 (transfer); minus 0.0550 to plus 0.0315 (AUROC)
- **note**: Primary reading at the widened contrast. The transfer fall is what clears its bar. The AUROC tolerance is not certified: the change is minus 0.0111 with an interval of minus 0.0550 to plus 0.0315, so the data admit a loss larger than the 0.045 tolerance, and a preservation claim needs the lower bound to exclude one. An earlier note read the upper bound as the bound that matters, which is the wrong end of the interval for preservation. At sigma 4 on the same panel the AUROC cost is a real loss on both representations, so what holds across the blur grid is the transfer fall and not the AUROC.
- **source**: widened-panel mechanism run (not in the delivered files), quoted
- **checkable here**: no
- **provenance**: path:research/border_auroc_20261213/outputs/auroc_border_summary.json
- **paper**: section 4

### V06

- **outcome**: full-frame smoothing: transfer fall and AUROC cost at sigma 6
- **cohort**: 81 pairs, 162 evaluation subjects, positive class CDR 0.5 or worse
- **denominator**: 81 pairs
- **estimate**: transfer 0.957 to 0.423, difference minus 0.533; AUROC 0.759 to 0.749, difference minus 0.0095
- **interval**: minus 0.607 to minus 0.467 (transfer); minus 0.0636 to plus 0.0420 (AUROC)
- **note**: The upper bound is inside the 0.045 tolerance and the lower bound, minus 0.0636, is outside it, so the AUROC tolerance is not certified on this representation either. An earlier note read the upper bound as the one that mattered and called it the number not to lean on; the correct reading is that neither representation certifies preservation.
- **source**: widened-panel mechanism run (not in the delivered files), quoted
- **checkable here**: no
- **provenance**: path:research/border_auroc_20261213/outputs/auroc_border_summary.json
- **paper**: section 4

### V07

- **outcome**: smoothing on untouched people: AUROC and transfer produced by the same run at the fitted sigma
- **cohort**: 162-person Route A panel; 235 AUROC subjects, 117 fitting; 60 untouched people held out of the fit
- **denominator**: 60 untouched people
- **estimate**: 2D interior AUROC 0.6221 vs 0.6221, transfer 0.452 vs 0.449; 2D full AUROC 0.6117 vs 0.6119, transfer 0.418 vs 0.415
- **interval**: paired 95 per cent, AUROC minus 0.0034 to plus 0.0034 and minus 0.0024 to plus 0.0026; transfer minus 0.0073 to plus 0.0020 and minus 0.0126 to plus 0.0066; the 3D full arm at 3.5 mm runs minus 0.0121 [-0.0382, +0.0115] on AUROC and plus 0.0218 on transfer, and every arm whose label changes does so on an AUROC gap of 0.0001 to 0.0002
- **note**: At the fitted sigma the smoothed arm and the model are indistinguishable on both outcomes in all four arms: every paired interval contains zero, no arm reaches does-not-explain, and the readout survives to 4 mm of smoothing. The widest arm is 3D full at 3.5 mm, AUROC minus 0.0121 [-0.0382, +0.0115] and transfer plus 0.0218 [-0.0055, +0.0527], an interval wider than the band, which the pre-registration said would be reported as a limit on the answer. Every arm whose verdict label changes between the two readings does so on an AUROC gap of 0.0001 to 0.0002.
- **source**: routeA-smoothing-20261212, out/smoothing.json, verdicts and modes, regenerated
- **checkable here**: yes
- **provenance**: archive:routeA-smoothing-20261212
- **paper**: section 4

### V08

- **outcome**: sigma in physical units, with resolution and the kernel dimensionality
- **cohort**: 162-person Route A panel, four arms
- **denominator**: four arms
- **estimate**: grid 0.5 to 4.0 mm; 2D in-plane primary at 1.25 mm rows by 1.00 mm columns; 3D isotropic secondary; fitted sigma 0.5 mm at the grid edge in three of four arms and 3.5 mm in the fourth
- **interval**: none reported
- **note**: Sigma is not identified. Three arms hit the 0.5 mm edge of the grid and the fourth picks 3.5 mm off a non-monotone curve spanning 0.003, so sigma is a stated limit rather than a fitted value and no conclusion rests on its magnitude. The grid was fixed before the run.
- **source**: routeA-smoothing-20261212, README_RUN.md "Sigma in physical units" and the header of out/smoothing.json, regenerated
- **checkable here**: yes
- **provenance**: archive:routeA-smoothing-20261212
- **paper**: section 4

### V09

- **outcome**: pre-registered tolerances and decision rule
- **cohort**: 162-person Route A panel; 60 untouched people
- **denominator**: untouched people
- **estimate**: plus or minus 0.02 AUROC and plus or minus 0.05 transfer, 2,000-draw paired bootstrap
- **note**: The rule as written: explains if both paired intervals lie inside the band and the point estimates do not favour the model in either outcome. AUROC is higher-is-better and transfer lower-is-better, so the wording resolves to point AUROC at or above zero and point transfer at or below zero: on that reading one arm reads explains, 2D full frame at plus 0.0002 and minus 0.0026, and three are inconclusive. The code as it ran required AUROC at or below zero, and on that reading two arms read explains, both interior, and two are inconclusive. No arm reads does-not-explain under either reading. The stored verdict field is the code's; the wording governs and is the reading the paper quotes. The package first summarised the wording as all four inconclusive, which required transfer at or above zero and so mirrored the sign again on the other half; the corrected package of 2026-12-12 14:10 records that in its own correction note, and both misreadings have the same shape, one per half of the clause.
- **source**: routeA-smoothing-20261212, PRE_REGISTRATION_smoothing.md, timestamped 09:00 before any number, citation
- **checkable here**: no
- **provenance**: archive:routeA-smoothing-20261212
- **paper**: section 4

### N01

- **outcome**: image-level train/validation/test split
- **cohort**: assigned starter notebook
- **denominator**: all images
- **estimate**: 70/15/15
- **note**: The starter notebook's own make_splits cell, quoted verbatim in research/oasis_starter_notebook_20261212 and pinned by sha256 bf84556255ed98e7878e717d8cd215d8e21c785bac6745b166f818565ac10e0d. It is a stratified train_test_split over the image frame at SEED 0, test_size 0.15 and 0.15/0.85 of the remainder, and the notebook calls it a naive default and asks the student to decide whether it is valid. Executed at its own seed on 86,437 rows it returns 60,507 / 12,965 / 12,965. The notebook is the assignment attachment on the delivery email of 11 Dec 2026 and is not redistributed. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: OASIS1 starter notebook.ipynb, the make_splits cell, run unmodified at its own SEED 0, regenerated
- **checkable here**: no
- **provenance**: path:research/oasis_starter_notebook_20261212/outputs/split.json
- **paper**: section 1

### N02

- **outcome**: gallery construction
- **cohort**: embedding dump
- **estimate**: 347 subjects x 61 slices = 21,167 slices
- **note**: Not the delivered export: the dump pins one series per subject by design.
- **source**: embedding dump, one series pinned per subject (research record, section 3), cohort
- **checkable here**: no
- **provenance**: no artefact in repo:embedding dump, one series pinned per subject; the dump was never delivered, so the 347 by 61 gallery exists only in the record [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 1

### N03

- **outcome**: share of slices whose nearest neighbour is the same person
- **cohort**: embedding dump, 21,167-slice gallery
- **denominator**: 21,167 slices
- **estimate**: 0.9565 (95.65 percent)
- **note**: Published slice-level accuracies near 0.99 are consistent with this retrieval rate.
- **source**: nearest-neighbour gallery over the embedding dump (run not in the delivered files), quoted
- **checkable here**: no
- **provenance**: no artefact in repo:nearest-neighbour gallery over the embedding dump; the gallery run's outputs were never delivered, and experiments/21_reconstructions/recon_gallery.py needs feat258_compact.npz, which is not shipped [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 1

### N04

- **outcome**: same-person rate at five neighbours
- **cohort**: embedding dump, 21,167-slice gallery
- **denominator**: 21,167 slices
- **estimate**: 0.9918
- **source**: nearest-neighbour gallery over the embedding dump (run not in the delivered files), quoted
- **checkable here**: no
- **provenance**: no artefact in repo:nearest-neighbour gallery over the embedding dump; the gallery run's outputs were never delivered, and experiments/21_reconstructions/recon_gallery.py needs feat258_compact.npz, which is not shipped [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 1

### N05

- **outcome**: same-person rate at every k, grouped by subject
- **cohort**: patient-grouped gallery
- **denominator**: 21,167 slices
- **estimate**: 0.0
- **source**: by construction: a subject-grouped gallery cannot return the subject as a neighbour, derived
- **checkable here**: no
- **provenance**: path:docs/writeup.md
- **paper**: section 1

### N06

- **outcome**: slice rows per partition
- **cohort**: delivered slice export
- **estimate**: 86,437 rows per partition, 172,874 in all
- **note**: Row count of the delivered export, one row per slice-partition. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: data/predictions/slice_predictions.csv (from oasis_slice_predictions_kaggle-4505ee3e.csv), regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/slice_aggregation.json
- **paper**: section 1

### N07

- **outcome**: per-class recall at subject level
- **cohort**: 347 subjects, linear 16x16, patient-grouped
- **denominator**: 266 / 58 / 21 / 2 subjects
- **estimate**: 0.951 / 0.155 / 0.000 / 0 of 2
- **note**: Argmax recalls; recomputed from the delivered subject predictions.
- **source**: data/predictions/subject_predictions.csv, regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/table1_mcnemar.json
- **paper**: section 1

### N08

- **outcome**: how often each model predicts the two smallest classes
- **cohort**: 347 subjects, both models, patient-grouped
- **denominator**: 21 mild, 2 moderate
- **estimate**: linear: mild predicted 7 times, 0 correct; CNN: mild predicted 5 times, 2 correct; neither predicts moderate
- **note**: Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: data/predictions/subject_predictions.csv, regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/table1_mcnemar.json
- **paper**: section 1

### N09

- **outcome**: per-class recall at subject level
- **cohort**: 347 subjects, from-scratch CNN, patient-grouped
- **denominator**: 266 / 58 / 21 / 2 subjects
- **estimate**: 0.6880 / 0.6207 / 0.0000 / 0.0000
- **note**: Re-run 2026-12-14, patient-grouped arm, support 266 / 58 / 21 / 2; moved from 0.992 / 0.052 / 0.095 / 0.000, which came from the delivered subject predictions, not retained here. Per-class recalls replaced 2026-12-15 by `cnn_refit_20261215`; the 14 December values were 0.7556 / 0.5690 / 0 / 0 grouped and 0.9887 / 0.4483 / 0.6190 / 0 slice-random. Provenance moved to the run table, which carries every run's per-class recalls: the results/ directory is not committed, so a clone could not open the old path.
- **source**: cnn_refit_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:docs/run-table.md
- **paper**: section 2

### N10

- **outcome**: per-class recall at subject level
- **cohort**: 347 subjects, from-scratch CNN, slice-random
- **denominator**: 266 / 58 / 21 / 2 subjects
- **estimate**: 0.9887 / 0.3966 / 0.5714 / 0.0000
- **note**: Re-run 2026-12-14, slice-random arm, support 266 / 58 / 21 / 2; moved from 0.808 / 0.603 / 0.857 / 0.000, which came from cnn_cancellation_2026-12-12 and was never backed. Same arm as C01 and C02: quoted, not re-derivable from the delivered exports. Rerun and verdict, 2026-12-13: Per-class recall at subject level, slice-random arm, CNN, on support 266 / 58 / 21 / 2. Original 0.808 / 0.603 / 0.857 / 0.000, rerun 0.9887 / 0.3966 / 0.5714 / 0.0000, differences +0.1807 / -0.2064 / -0.2857 / 0.0000. The rerun trades recall on both rare classes for near-perfect Non Demented recall: 303 of 347 subjects predicted Non Demented, 29 very mild, 15 mild, 0 moderate. Rerun on 2026-12-13 in research/cnn_rerun_20261213: ten fits, 2 arms x 5 folds, 3 epochs, torch seed 1234, the documented recipe, per-slice probabilities held and hashed in the probe. It does not agree with the row, so the row is not reproduced. The tree's own rebuild at the same recipe differs from the row too (0.8703 / 0.5140, grouped 0.6744 / 0.3312, McNemar 84 vs 16), so the disagreement is not the quoted run alone, and the 51-construction sweep in experiments/16_cnn_reconstruction_sweep never reproduced the published pair either. The original arm's own code, seed, widths, epoch count and fold population were never recorded, so no rerun can be the original run. Determinism, measured rather than assumed: the same fit (patient-grouped fold 2, 4,400 eval slices) was run twice more with everything identical, and both repeats are byte-identical to the run this probe shipped - max absolute difference 0.0, per-slice probability sha256 8da84b0186ee1d5a in all three, identical predicted counts. So the gap between the row and this run is not run-to-run noise on this machine; it is a difference between machines, and what this box does is reproducible to the bit. Per-class recalls replaced 2026-12-15 by `cnn_refit_20261215`; the 14 December values were 0.7556 / 0.5690 / 0 / 0 grouped and 0.9887 / 0.4483 / 0.6190 / 0 slice-random. Provenance moved to the run table, which carries every run's per-class recalls: the results/ directory is not committed, so a clone could not open the old path.
- **source**: cnn_refit_20261215, regenerated
- **checkable here**: no
- **provenance**: path:docs/run-table.md
- **paper**: section 2

### N11

- **outcome**: class priors and the accuracy arithmetic they imply
- **cohort**: 347 subjects, from-scratch CNN
- **denominator**: 347 subjects
- **estimate**: priors 0.767 / 0.167 / 0.060; -0.184 on 0.767 costs 0.141; +0.551 on 0.167 gains 0.092; +0.762 on 0.060 gains 0.046; net -0.003
- **note**: Every input is a per-class recall from N09 or N10; the sum is the measured accuracy change.
- **source**: arithmetic over N09 and N10, derived
- **checkable here**: no
- **provenance**: path:claims/claim_table.csv
- **paper**: section 2

### N12

- **outcome**: accuracy and balanced-accuracy cost of the naive split, in points
- **cohort**: official OASIS-1 release, 205 subjects
- **denominator**: 205 subjects
- **estimate**: 0.937 / 0.924 to 0.607 / 0.549 = 33 and 38 points
- **source**: arithmetic over O01-O04, derived
- **checkable here**: no
- **provenance**: path:claims/claim_table.csv
- **paper**: section 2

### N13

- **outcome**: the gap between accuracy and balanced accuracy that predicts the sign of the inflation
- **cohort**: the four arms in Table 1 and the official release
- **denominator**: 4 arms
- **estimate**: at or below 0.05 every class gains; at 0.3 or more one class pays
- **note**: A reading rule, offered as a heuristic, not a tested threshold.
- **source**: derived from the arm-level gaps in L01-L08, C01-C04 and O01-O04, derived
- **checkable here**: no
- **provenance**: path:claims/claim_table.csv
- **paper**: section 2

### N14

- **outcome**: pair cohort construction
- **cohort**: OASIS-1, documented repeats
- **denominator**: 205 subjects
- **estimate**: 135 at CDR 0, 70 at CDR 0.5, 70 disjoint pairs, 65 targeted, 75 untouched
- **source**: pair construction run (not in the delivered files), cohort
- **checkable here**: no
- **provenance**: path:experiments/03_wrong_label_adoption/panel_definition.md
- **paper**: section 3

### N15

- **outcome**: 1-NN wrong-label adoption and the paired movement contrast
- **cohort**: 65 targeted / 75 untouched
- **denominator**: 140 subjects
- **estimate**: 1.000 / 0.000 / +1.000
- **interval**: [+1.000, +1.000]
- **note**: Reproduced: adoption 1.000 on the targeted subjects and 0.000 on the untouched (also T01), and the paired movement contrast +1.000.
- **source**: table2_oasis_2026-12-12, wrong_label/out/results_final.json, regenerated
- **checkable here**: no
- **provenance**: archive:table2_oasis_2026-12-12
- **paper**: section 3

### N16

- **outcome**: MLP wrong-label adoption and the paired movement contrast
- **cohort**: 65 targeted / 75 untouched
- **denominator**: 140 subjects
- **estimate**: 0.9846 / 0.0400 / +0.935; the mirror rerun gives +0.954, 0.019 higher
- **interval**: [+0.901, +0.963]
- **note**: Both terms are measured on the same 65 targeted subjects: the control is the equal-count unrelated swap on the targeted set, not over the whole resampled set. The paired movement contrast does not reproduce exactly: a fresh run on the same recipe gives +0.954 [+0.927, +0.979], each point estimate inside the other interval. Rerun against the public mirror (archive:table2_oasis_2026-12-12) settles the adoption half: 0.9846 targeted and 0.0400 untouched reproduce to three decimals. It does not settle the movement: the rerun's corresponding cell, positive_control/mlp/diff, is +0.954 [+0.927, +0.979], which is 0.019 higher than the +0.935 published here, with overlapping intervals. Adoption settled, movement not, and the miss is 0.019 rather than rounding.
- **source**: wrong-label transfer run (not in the delivered files), quoted
- **checkable here**: no
- **provenance**: path:research/gate_wronglabel_20261213/delivered/gate_results.json
- **paper**: section 3

### N17

- **outcome**: nearest-centroid wrong-label adoption and the paired movement contrast
- **cohort**: 65 targeted / 75 untouched
- **denominator**: 140 subjects
- **estimate**: 0.7385 / 0.2000 / +0.417, quoted at three decimals as 0.738 / 0.200
- **interval**: [+0.303, +0.523]
- **note**: Both terms are measured on the same 65 targeted subjects: the control is the equal-count unrelated swap on the targeted set, not over the whole resampled set. The paired movement contrast does not reproduce exactly: +0.392 [+0.292, +0.475] against +0.417 [+0.303, +0.523], each point estimate inside the other interval. Rerun against the public mirror (archive:table2_oasis_2026-12-12) settles the adoption half: 0.7385 and 0.2000 reproduce to three decimals. The movement, +0.417, has no counterpart in that package's results_final.json: no column there is 0.417 at three decimals, and the rerun reports only the MLP movement row. Neither confirmed nor contradicted.
- **source**: wrong-label transfer run (not in the delivered files), quoted
- **checkable here**: no
- **provenance**: path:research/gate_wronglabel_20261213/delivered/gate_results.json
- **paper**: section 3

### N18

- **outcome**: logistic wrong-label adoption and the paired movement contrast
- **cohort**: 65 targeted / 75 untouched
- **denominator**: 140 subjects
- **estimate**: 0.8000 / 0.2133 / +0.406, quoted at three decimals as 0.800 / 0.213
- **interval**: [+0.324, +0.486]
- **note**: Both terms are measured on the same 65 targeted subjects: the control is the equal-count unrelated swap on the targeted set, not over the whole resampled set. The paired movement contrast does not reproduce exactly: +0.391 [+0.314, +0.462] against +0.406 [+0.324, +0.486], each point estimate inside the other interval. Rerun against the public mirror (archive:table2_oasis_2026-12-12) settles the adoption half: 0.8000 and 0.2133 reproduce to three decimals. The movement, +0.406, has no counterpart in that package's results_final.json, which reports only the MLP movement row. Neither confirmed nor contradicted.
- **source**: wrong-label transfer run (not in the delivered files), quoted
- **checkable here**: no
- **provenance**: path:research/gate_wronglabel_20261213/delivered/gate_results.json
- **paper**: section 3

### N19

- **outcome**: 5-NN wrong-label adoption and the paired movement contrast
- **cohort**: 65 targeted / 75 untouched
- **denominator**: 140 subjects
- **estimate**: 0.7538 / 0.2267 / +0.391, quoted at three decimals as 0.754 / 0.227
- **interval**: [+0.323, +0.464] as quoted; it reproduces from neither delivered folder: gate gives [+0.315, +0.440] and path3 gives [+0.318, +0.468]
- **note**: Both terms are measured on the same 65 targeted subjects: the control is the equal-count unrelated swap on the targeted set, not over the whole resampled set. The paired movement contrast does not reproduce exactly: +0.378 [+0.315, +0.440] against +0.391 [+0.323, +0.464], each point estimate inside the other interval. Rerun against the public mirror (archive:table2_oasis_2026-12-12) settles the adoption half: 0.7538 and 0.2267 reproduce to three decimals. The movement, +0.391, has no counterpart: the package's only column at 0.391 is main/logistic/diff, a different readout, so it is not a match. Neither confirmed nor contradicted. The quoted interval reproduces from neither probe folder; the point estimate 0.391 is identical in both, so only the interval is unresolved. Archive: oasis_wronglabel_20261213 sha256 ef636aed9739a74e5eb170b6fb001aaf6a006e8f2ec311d74b7df4ec560522c1.
- **source**: wrong-label transfer run (not in the delivered files), quoted
- **checkable here**: no
- **provenance**: archive:oasis_wronglabel_20261213
- **paper**: section 3

### N20

- **outcome**: the threshold fixed before the run
- **cohort**: MLP movement contrast
- **estimate**: 10 points
- **note**: The pre-registration this cites was recorded before the run and was never saved: it is not in this repository, not in the delivered packages and not in any archive held here. The ten-point threshold it fixes is therefore stated in the paper and in this table with no document behind it anywhere, which is a gap rather than a pending job. Closed by citation on 2026-12-13: section 7 of the frozen pre-registration for the Dallas magnitude test states that the transfer threshold fixed before the run is 10 percentage points. That corroborates the bar and shows it pre-dates the run; it is not the document that fixed it, and that document is still not in this tree.
- **source**: pre-registration, recorded before the transfer run, citation
- **checkable here**: no
- **provenance**: path:docs/pre-registration/pre-registration-dallas-magnitude-2026-12-12.md
- **paper**: section 3

### N21

- **outcome**: labels swapped: full ring against partial swap
- **cohort**: mixed-label arms
- **estimate**: 140 labels in the full swap, 65 in the partial
- **source**: wrong-label transfer design (not in the delivered files), cohort
- **checkable here**: no
- **provenance**: path:experiments/03_wrong_label_adoption/panel_definition.md
- **paper**: section 3

### N22

- **outcome**: the difference between the two adoption columns, beside the movement contrast
- **cohort**: MLP, Table 2
- **denominator**: 140 subjects
- **estimate**: 0.985 - 0.040 = 0.945 against a movement of 0.935
- **note**: The two are different quantities; the caption says so.
- **source**: arithmetic over N16, derived
- **checkable here**: no
- **provenance**: path:claims/claim_table.csv
- **paper**: section 3

### N23

- **outcome**: similarity rule, accuracy of predicting a flip
- **cohort**: MLP, 140 people x 2 mixed arms
- **denominator**: 280 subject-arm observations
- **estimate**: 0.725, sensitivity 0.729, specificity 0.721, confusion 102 / 39 / 38 / 101, permutation p < 0.0005
- **note**: The rule was fixed before any per-subject outcome was computed. The script ships in the tree and computes accuracy, sensitivity, specificity, the four confusion cells and a 2,000-draw permutation p; the output it writes was never in a delivered package, so the values stay quoted until that output lands.
- **source**: experiments/05_magnitude/rule.py in the tree (the script that computes it); its output results_rule.json is in no delivered package, quoted
- **checkable here**: no
- **provenance**: path:experiments/05_magnitude/rule.py
- **paper**: section 4

### N24

- **outcome**: out-of-sample accuracy of the two covariate rules against the majority baseline
- **cohort**: 140 people split in half
- **estimate**: near-tie 0.693 against 0.707; low-confidence 0.721 against 0.707
- **note**: Nothing computes either rule: no script in the delivered packages or in the tree computes a covariate rule, and no output contains 0.693 or 0.721. The two numbers appear only in this table and in the write-up, so they were never a delivered result and are marked unsupported rather than quoted. What would close them is the code or the output of the rule run that produced them.
- **source**: covariate rule run (not in the delivered files), unsupported
- **checkable here**: no
- **provenance**: unsupported
- **paper**: section 4

### N25

- **outcome**: smoothing detail: transfer fall, AUROC point estimate and upper bound, pre-registered bars
- **cohort**: full-frame representation
- **denominator**: 58 pairs
- **estimate**: transfer 0.336 and 0.446; AUROC -0.02 and -0.00; upper bounds +0.026 and +0.060; 0.20 bar; 0.02 tolerance; bound within 0.06
- **note**: A bounded absence at this sample size, not a demonstration that the cost is zero.
- **source**: smoothing_crossover_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/smoothing_crossover_20261213/outputs/claim_rows.json
- **paper**: section 4

### N26

- **outcome**: donor arm: class collapse and movement toward the donor class
- **cohort**: donor arm
- **estimate**: balanced accuracy 0.500 for four readouts and 0.507 for 5-NN; score moves toward the donor class by 0.334 to 0.464
- **note**: move_toward_donor_label: correct-arm score minus donor-arm score, mean over all 140 evaluation subjects, every donor CDR 0. MLP, nearest centroid and logistic predict a single class for all 140. Not per-targeted and not control-adjusted. No delivered package carries donor-arm code, a donor assignment or donor scores, and the assignment rule was never recorded, so a rerun would be a reconstruction with a rule this tree invented rather than the code that ran. The original donor-arm code or its assignment is what would close this row. Rerun as research/donor_140swap_20261213 on the public mirror: the tree's exp2.py reproduces the re-run's results_final.json bit for bit, and from it the donor arm's balanced accuracy, 0.500 on four readouts and 0.507 on 5-NN, and its movement range, 0.334 to 0.464, come back at the precision the row writes. The assignment that reproduces them is exp2.py's nearest-age same-sex unpaired CDR 0 control, which is evidence about the rule rather than a record of it. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: donor_140swap_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/donor_140swap_20261213/outputs/results.json
- **paper**: section 5

### N27

- **outcome**: identity cohort
- **cohort**: reliability subset
- **denominator**: 20 held-out people
- **estimate**: all aged 19 to 34, all non-demented
- **source**: reliability subset of the release (not in the delivered files), cohort
- **checkable here**: no
- **provenance**: no artefact in repo:reliability subset of the release; no file in the tree lists which 20 held-out people make up the subset [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 5

### N28

- **outcome**: CNN subsample
- **cohort**: quarter sample
- **estimate**: 22,672 of 86,437 slices, every fourth slice of every series
- **note**: Repeated from the arm's own description, which has no artefact behind it: the only thing delivered from that arm is subject-level scores for the grouped partition, which carry no slice count for it. Recorded as unverified rather than path-backed, because the file this row used to cite cites this table.
- **source**: CNN run design (not in the delivered files), cohort
- **checkable here**: no
- **provenance**: no artefact in repo:claim table note; the CNN run's every-fourth-slice subsample is recorded nowhere in the tree [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 5

### N29

- **outcome**: reconciliation count
- **cohort**: the whole audit
- **denominator**: 15 results
- **estimate**: 7 reproduced, 6 did not
- **note**: A manual audit of fifteen published results on this benchmark, each traced to its primary source: seven survive as estimates of subject-level performance, six do not, and two cannot be audited because their papers do not state the split. Five of the papers the audit covers are quoted in this table, X04 to X08. The audit's own table was not delivered into this repository and no script was written for it, so this count summarises a record that is not here.
- **source**: count over this table, summary
- **checkable here**: no
- **provenance**: path:claims/claim_table.csv
- **paper**: section 5

### N30

- **outcome**: the withdrawn stability claim and what replaced it
- **cohort**: four readouts of one embedding set
- **estimate**: 0.455 against 0.394 withdrawn; spread 0.936 against 0.911; ordering holds eleven of twelve
- **note**: Recorded as withdrawn, with the ordering kept.
- **source**: readout comparison (not in the delivered files), quoted
- **checkable here**: no
- **provenance**: no artefact in repo:readout comparison; the comparison's outputs were never delivered, so the withdrawn pair it describes exists only in the record [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 5

### N31

- **outcome**: slices per subject in the design-effect calculation
- **cohort**: delivered slice export
- **denominator**: 347 subjects
- **estimate**: 86,437 / 347 = 249
- **note**: The slice-level McNemar is descriptive for this reason.
- **source**: arithmetic over N06, derived
- **checkable here**: no
- **provenance**: path:claims/claim_table.csv
- **paper**: section 5

### N32

- **outcome**: movement toward the wrong label in the untouched group
- **cohort**: 75 untouched subjects
- **denominator**: 75 subjects
- **estimate**: 1-NN 0.000; MLP +0.009; nearest centroid -0.066; logistic -0.085; 5-NN +0.027
- **note**: The control-adjusted column reproduces to 0.0003: 0.0000, 0.0267, -0.0661, -0.0851 and 0.0091 against 0.000, 0.027, -0.066, -0.085 and 0.009. Point estimates. Negative for centroid and logistic, so leaving this column out understates those two.
- **source**: table2_oasis_2026-12-12, wrong_label/out/n32_definitions.json, computed by n32_check.py, regenerated
- **checkable here**: no
- **provenance**: archive:table2_oasis_2026-12-12
- **paper**: section 3

### N33

- **outcome**: difference in differences on movement toward the wrong label
- **cohort**: 65 targeted against 75 untouched
- **denominator**: 140 subjects
- **estimate**: 1.000, 0.926, 0.483, 0.491, 0.364
- **note**: The estimator the design requires: targeted movement minus the untouched control-adjusted movement.
- **source**: arithmetic over N15-N19 and N32, derived
- **checkable here**: no
- **provenance**: path:claims/claim_table.csv
- **paper**: section 3

### N34

- **outcome**: bootstrap seed used for every interval and for the permutation test
- **cohort**: the three regenerated results
- **estimate**: 20261212
- **note**: Recorded in each provenance record; a re-seeded bootstrap reproduces the intervals to within a couple of thousandths. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: provenance/table1_four_cells.json, provenance/table1_mcnemar.json, provenance/fig1_inflation.json, regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/table1_four_cells.json
- **paper**: section 5

### N35

- **outcome**: identity readouts when the person is not in training
- **cohort**: the same 20 people withheld from training
- **denominator**: 4 readouts
- **estimate**: 0.460 to 0.482
- **note**: Every readout at chance, which is what makes the arm A ceiling credible. Rerun as research/cross_session_identity_20261213 on the same protocol: every readout at or below chance as the row says, but below its range, 0.388 to 0.452 against 0.460 to 0.482, person-level 5-fold over the twenty with 1-NN 0.452, centroid 0.416, logistic 0.388 and MLP 0.418. The arm still holds qualitatively; its range does not reproduce. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: identity_cross_session_2026-12-12, quoted with a recorded partial rerun
- **checkable here**: no
- **provenance**: path:research/cross_session_identity_20261213/outputs/identity_grid.json
- **paper**: section 5

### N36

- **outcome**: identity readouts under a deranged label
- **cohort**: the same 20 people present, each carrying another person label
- **denominator**: 4 readouts
- **estimate**: 0.494 to 0.512
- **note**: Chance as well: the score tracks agreement between deranged and true labels, so this confirms the scoring path rather than identity. Rerun as research/cross_session_identity_20261213: all four readouts at 0.492, which is 0.002 under the published floor of 0.494. Marginal, and reported as outside the interval rather than rounded into it. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: identity_cross_session_2026-12-12, quoted with a recorded partial rerun
- **checkable here**: no
- **provenance**: path:research/cross_session_identity_20261213/outputs/identity_grid.json
- **paper**: section 5

### N37

- **outcome**: donor arm wrong-label movement against the unrelated-swap control
- **cohort**: donor arm, 140 evaluation subjects
- **denominator**: 140 subjects
- **estimate**: 0.169 to 0.462
- **note**: A different quantity from the donor-class movement in N26; it is the only donor number that may be called wrong-label movement. No delivered package carries donor-arm code, a donor assignment or donor scores, and the assignment rule was never recorded, so a rerun would be a reconstruction with a rule this tree invented rather than the code that ran. The original donor-arm code or its assignment is what would close this row. Rerun as research/donor_140swap_20261213 reproduces 0.169 to 0.462 over the 65 targeted subjects. Over all 140 the same quantity is 0.146 to 0.500, so the row's own numbers are what fix the denominator at 65.
- **source**: donor_140swap_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/donor_140swap_20261213/outputs/results.json
- **paper**: section 5

### N38

- **outcome**: person-specific movement toward the wrong label, 65-swap against 140-swap
- **cohort**: 65 targeted subjects, 65-swap against 140-swap
- **denominator**: five readouts
- **estimate**: 1-NN 1.000 and 1.000; 5-NN 0.375 and 0.388; nearest centroid 0.441 and 0.455; logistic 0.448 and 0.397; MLP 0.956 and 0.952
- **note**: Holds on four of five readouts; logistic falls. Person-specific movement needs no control, so this is the primary form of the claim. A fresh run reproduces the 65-swap column, 1.0000, 0.3754, 0.4411, 0.4478 and 0.9559, but the per-subject table behind the published 65-subject value was withheld from the package and the 140-subject figure it does carry is a different denominator, so the row stays quoted. Rerun against the public mirror (archive:table2_oasis_2026-12-12): the 5-NN first number, 0.375, matches main/5nn/d3m at 0.3754 and the nearest-centroid first number, 0.441, matches main/centroid/d3m at 0.4411. The second number of every pair (1.000, 0.388, 0.455, 0.397, 0.952) has no column in that file at three decimals, and neither do the logistic first number 0.448 nor the MLP pair. Two cells reproduce, the rest have no counterpart. Rerun as research/donor_140swap_20261213: both columns come back on the 65 targeted subjects, 1.000 and 1.000, 0.375 and 0.388, 0.441 and 0.455, 0.448 and 0.397, 0.956 and 0.952, so the second number of every pair is the 140-swap arm and the earlier reading that it has no counterpart is superseded. The all-140 average the tree stored, 0.434, 0.423, 0.352 and 0.909 for 5-NN, centroid, logistic and MLP, is a different denominator and is not this column. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: donor_140swap_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/donor_140swap_20261213/outputs/results.json
- **paper**: section 3

### N39

- **outcome**: control-adjusted movement toward the wrong label, 65-swap against 140-swap
- **cohort**: 65 targeted subjects, 65-swap against 140-swap
- **denominator**: five readouts
- **estimate**: 1-NN 1.000 and 1.000; 5-NN 0.391 and 0.403; nearest centroid 0.417 and 0.431; logistic 0.406 and 0.355; MLP 0.935 and 0.931
- **note**: Secondary reading: the 140-swap arm has no magnitude-matched control, so these are computed against a 65-flip control of half the size and are indicative rather than like-for-like. The Table 2 re-run computes this quantity in its diff field: 1.0000, 0.3782, 0.3922, 0.3907 and 0.9540 against the published 1.000, 0.391, 0.417, 0.406 and 0.935. That is the same small shift T04 records as within noise, so the row keeps the published numbers rather than the fresh ones. No counterpart at all. The rerun's results_final.json carries per-readout d3m, d42 and diff columns and none of them is any of these numbers; its control-adjusted column is the 65-flip control, which is the reading N38 carries, not this 140-swap one. Unverified, and the package cannot settle it. Rerun as research/donor_140swap_20261213: with the control on the same 65 subjects the published column reproduces exactly, 1.000, 0.391, 0.417, 0.406 and 0.935, and the gap to exp2.py's diff field, 1.000, 0.378, 0.392, 0.391 and 0.954, is the control's denominator and not run-to-run noise: diff subtracts a control averaged over all 140 while the movement term is over the 65. The row's numbers stand; the reading of the gap does not. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: donor_140swap_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/donor_140swap_20261213/outputs/results.json
- **paper**: section 3

### N40

- **outcome**: equivalence tolerance and panel size, fixed before the run
- **cohort**: widened panel
- **denominator**: 81 pairs, 162 subjects
- **estimate**: 0.045 tolerance; positive class CDR 0.5 or worse
- **note**: A different clinical contrast from the 58-pair run: same measurement, different task.
- **source**: pre-registration for the widened run, citation
- **checkable here**: no
- **provenance**: no artefact in repo:pre-registration for the widened run; the document is not in the tree: docs/pre-registration/ holds five pre-registration protocols and no widened-panel one [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 4

### N41

- **outcome**: baseline AUROC on the narrow and widened panels
- **cohort**: sigma-0 AUROC, two panels
- **denominator**: 58 and 81 pairs
- **estimate**: 0.777 on the 58-pair panel, 0.758 on the 81-pair panel
- **note**: Not to be differenced: the panel and the clinical contrast both changed.
- **source**: smoothing_crossover_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/smoothing_crossover_20261213/outputs/claim_rows.json
- **paper**: section 4

### N42

- **outcome**: provenance split of the table's rows
- **cohort**: the claim table itself, all of it
- **denominator**: 292 rows
- **estimate**: 179 path, 72 archive, 5 quoted, 35 no artefact in repo, 1 unsupported
- **note**: As of the LaTeX three-pager cutover: 292 rows with 179 path. The census the paper's production note quotes, counted with this row included, so a reader who counts the table finds these numbers and not one fewer. The field is machine-checked by scripts/check_provenance.py, and the counts by scripts/check_census.py, so a row that points nowhere stops the build and a census that drifts from its own table stops it too. History, each move dated: 183 rows on 2026-12-13 when N19 was re-provenanced to the delivered archive and N43 and N44 were added from it; 193 rows when the border and shell rows N45 to N54 were added from a reported run with no folder in the tree; 212 rows when the task 2 anatomy rows were merged in. The closure of 2026-12-13 then moved 27 rows off unverified and left every number in the table untouched. The AFIDs anatomy delivery was migrated into research/anatomy_afids_20261213 and seven of its eighteen rows now name the file that carries each number. The border, mask and widened-panel delivery was migrated into research/border_auroc_20261213 and nine more rows name it, six border readouts, the ring composition, and V05 and V06, which reproduce to every digit. N16, N17 and N18 now name the gate sweep's results, which carry their adoption and pull values exactly. Five rows that quote a publication are counted as quoted, each with its citation and locator. N51 and N52 were reconciled from the run's own arm means, which give the rows' numbers and show the delivery's summary d-values to be the transcription, and P37's sentence was corrected against the placement file that contradicted it. The 55 rows still unverified each carry a sentence saying what is missing and whether an artefact could exist at all. P27 then closed from the public AFIDs-OASIS release, committed with a sha256 manifest, which reproduces its 26.4 and 1.4 exactly over all 30 subjects and shows its old denominator of 27 to have been the export subset. N01 then closed from the starter notebook itself, pulled from the email that delivered it and quoted at its one split function, which returns 70.00 / 15.00 / 15.00 at its own seed. So of the 212 rows at that point, 81 named a path in the repository, 72 a run package listed in provenance/archives.txt, 5 a published source, 53 a run no one has re-run here and 1 nothing at all; that last one is N24. Later closures moved rows onto files in the tree and left every number untouched. 243 rows on 2026-12-13 when three were added for numbers a committed canvas printed with no row behind them: N84, the 140-swap vote fraction, N85, the k = 4 adoption share, and P39, the mean position difference, all three path-provenanced. 244 rows on 2026-12-13 when N86 was added for the second committed Kaggle run, path-provenanced like the three before it; 246 rows when N87 and N88 were added for the two cohorts that would settle what section 5 leaves open, one quoted from a public release and one path-provenanced to the pre-registration that cites it. 249 rows when C14, C15 and C16 were added for the pinned CNN's device comparison, its do-nothing line and its collapsed random arm, all three path-provenanced. 250 rows when N89 was added for the realised split overlap, path-provenanced to the replay that prints it. 253 rows when N90, N91 and N92 were added after a survey of prose-only numbers: N90 is the CNN rerun's grouped cells and its McNemar pair, path-provenanced like the rows around it, and N91 and N92 are two sets of numbers that stood in prose with nothing behind them, the gradient-attribution readouts in README.md and the worked example in docs/evaluation.md, both of which now say so in the sentence that carries the numbers. Of the 256 rows, 142 name a path in the repository, 72 a run package listed in provenance/archives.txt, 5 a published source, 36 a row whose number exists and was run where this repository does not hold what a reviewer would need to regenerate it, and 1 nothing at all, N24. 37 rows in all name nothing a reviewer can open: these 36 and N24. On 2026-12-14 the six CNN rows C01, C02, C05, C06, C07 and N10 moved from path to no artefact: the only file they named was a rerun that contradicts them, and the arm they came from, run cnn_cancellation_2026-12-12, kept no outputs, so 133 path and 42 no artefact. On 2026-12-14 the six CNN rows C01, C02, C05, C06, C07 and N10, and N09 with them, moved from no artefact to path: research/cnn_arm_rerun_20261214 re-ran the arm with every artefact retained and the arrays hash identically to the committed rebuild, so 139 path and 36 no artefact. 256 rows on 2026-12-14 when C17, C18 and C19 were added for the linear settings sweep, all three path-provenanced to research/linear_settings_sweep_20261214/results/sweep_cells.json, so 142 path. 255 rows on 2026-12-15 when N88 was removed, a quoted cohort size for a cohort we do not hold, because access to it will not be available before the deliverable is due and no document names it any more, so 141 path. 254 rows on 2026-12-15 when N87 was removed, a quoted cohort size for a cohort we do not hold, because the documents no longer name it and it is not used by any number here, so 35 no artefact. 267 rows on 2026-12-15 when W01 to W06 were added for the exposure curve, all six path-provenanced to research/exposure_curve_20261215/outputs, so 147 path.
- **source**: count over this table, summary
- **checkable here**: no
- **provenance**: path:claims/claim_table.csv
- **paper**: section note

### N43

- **outcome**: signed effect on the 33 direction-matched CDR 0 targets, own-person minus unrelated corruption
- **cohort**: 205 subjects at CDR 0 or 0.5, 65 targeted, 65 unpaired controls
- **denominator**: 33 subjects
- **estimate**: 0.200
- **interval**: [+0.105, +0.297]
- **note**: Restriction specified after fitting. Direction-matched means the unrelated comparator changed labels the same way the own-person arm did.
- **source**: oasis_wronglabel_20261213, derived
- **checkable here**: no
- **provenance**: archive:oasis_wronglabel_20261213
- **paper**: section 3

### N44

- **outcome**: signed effect on the 32 targets with no direction match available, own-person minus unrelated corruption
- **cohort**: 205 subjects at CDR 0 or 0.5, 65 targeted, 65 unpaired controls
- **denominator**: 32 subjects
- **estimate**: 0.587
- **interval**: [+0.506, +0.670]
- **note**: The unrelated pool is all CDR 0, so no available subject can match a 1 to 0 corruption. Restricting the analysis also changes the target population, so 0.391 minus 0.200 does not isolate the effect of the mismatch.
- **source**: oasis_wronglabel_20261213, derived
- **checkable here**: no
- **provenance**: archive:oasis_wronglabel_20261213
- **paper**: section 3

### N45

- **outcome**: balanced accuracy from the full frame
- **cohort**: 266 / 58 / 21 / 2 panel; balanced accuracy chance 0.25
- **denominator**: subjects
- **estimate**: 0.2827
- **interval**: [0.255, 0.319]
- **note**: Class-stratified interval. Raw-accuracy framing against a 0.7666 majority baseline was the wrong denominator for a 266/58/21/2 panel. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: border and shell probes 2026-12-13, quoted
- **checkable here**: no
- **provenance**: path:research/border_auroc_20261213/outputs/auroc_border_summary.json
- **paper**: section 7

### N46

- **outcome**: balanced accuracy from borderfull
- **cohort**: 266 / 58 / 21 / 2 panel; balanced accuracy chance 0.25
- **denominator**: subjects
- **estimate**: 0.2755
- **interval**: [0.256, 0.299]
- **note**: Class-stratified interval. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: border and shell probes 2026-12-13, quoted
- **checkable here**: no
- **provenance**: path:research/border_auroc_20261213/outputs/auroc_border_summary.json
- **paper**: section 7

### N47

- **outcome**: balanced accuracy from the ring
- **cohort**: 266 / 58 / 21 / 2 panel; balanced accuracy chance 0.25
- **denominator**: subjects
- **estimate**: 0.2727
- **interval**: [0.254, 0.296]
- **note**: The ring is inside the head and outside the eroded interior; it is not brain-free. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: border and shell probes 2026-12-13, quoted
- **checkable here**: no
- **provenance**: path:research/border_auroc_20261213/outputs/auroc_border_summary.json
- **paper**: section 7

### N48

- **outcome**: balanced accuracy from the interior
- **cohort**: 266 / 58 / 21 / 2 panel; balanced accuracy chance 0.25
- **denominator**: subjects
- **estimate**: 0.2640
- **interval**: [0.248, 0.285]
- **note**: Class-stratified interval. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: border and shell probes 2026-12-13, quoted
- **checkable here**: no
- **provenance**: path:research/border_auroc_20261213/outputs/auroc_border_summary.json
- **paper**: section 7

### N49

- **outcome**: balanced accuracy from the silhouette
- **cohort**: 266 / 58 / 21 / 2 panel; balanced accuracy chance 0.25
- **denominator**: subjects
- **estimate**: 0.2588
- **interval**: [0.243, 0.278]
- **note**: Class-stratified interval. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: border and shell probes 2026-12-13, quoted
- **checkable here**: no
- **provenance**: path:research/border_auroc_20261213/outputs/auroc_border_summary.json
- **paper**: section 7

### N50

- **outcome**: balanced accuracy from outside the head
- **cohort**: 266 / 58 / 21 / 2 panel; balanced accuracy chance 0.25
- **denominator**: subjects
- **estimate**: 0.2462
- **interval**: [0.242, 0.249]
- **note**: The only interval that excludes chance, and it excludes it downward. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: border and shell probes 2026-12-13, quoted
- **checkable here**: no
- **provenance**: path:research/border_auroc_20261213/outputs/auroc_border_summary.json
- **paper**: section 7

### N51

- **outcome**: donor border swap, own-class score change, class-weighted and original models
- **cohort**: 266 / 58 / 21 / 2 panel; balanced accuracy chance 0.25
- **denominator**: subjects
- **estimate**: minus 0.299 (class-weighted); minus 0.1943 (original)
- **interval**: [-0.318, -0.276] and [-0.208, -0.179]
- **note**: 93.4 per cent of subjects negative in the class-weighted model. Decisions follow the donor class 0.784 against 0.354. Reconciled 2026-12-13: the delivery's summary gave -0.2969 and -0.1942, and the run's own arm means give -0.2992 and -0.1943, so the row stands and the summary was the transcription. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: border and shell probes 2026-12-13, quoted
- **checkable here**: no
- **provenance**: path:research/border_auroc_20261213/outputs/auroc_border_summary.json
- **paper**: section 7

### N52

- **outcome**: blackout of the border, own-class score change, both models
- **cohort**: 266 / 58 / 21 / 2 panel; balanced accuracy chance 0.25
- **denominator**: subjects
- **estimate**: minus 0.028
- **interval**: [-0.045, -0.006]
- **note**: The blackout moves the own-class score by less than the donor swap does on either model; the two are different edits against different references, so the comparison is a direction and not a ratio. A blackout-only design would have concluded the model barely uses the border. Reconciled 2026-12-13: the delivery's summary gave -0.0254, and the run's own arm means give -0.0282, so the row stands and the summary was the transcription. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: border and shell probes 2026-12-13, quoted
- **checkable here**: no
- **provenance**: path:research/border_auroc_20261213/outputs/auroc_border_summary.json
- **paper**: section 7

### N53

- **outcome**: composition of the retained ring
- **cohort**: 266 / 58 / 21 / 2 panel; balanced accuracy chance 0.25
- **denominator**: nine subjects, three per clinical group
- **estimate**: 28.3 per cent grey-white (0.230 to 0.356), CSF 14.2, scalp skull and muscle 58.0; 27.2 per cent of slice grey-white inside the ring (23.9 to 31.3) against 81.8 per cent in the interior
- **note**: FSL FAST labels, the pipeline own head and interior rule, median over the middle half of each volume. Axial only, and FAST derives from the session-average volume, so it is not independent of the release preprocessing. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: border and shell probes 2026-12-13, quoted
- **checkable here**: no
- **provenance**: path:research/border_auroc_20261213/outputs/auroc_border_summary.json
- **paper**: section 7

### N54

- **outcome**: export slice index equals native slice index
- **cohort**: 266 / 58 / 21 / 2 panel; balanced accuracy chance 0.25
- **denominator**: six subjects
- **estimate**: NCC 0.987 to 0.992 at indices 100, 130 and 145; mpr-1 to mpr-4 each match their native series at 0.988 to 0.989
- **note**: Offset zero. Neighbouring indices are clearly worse, so the match is a match and not a plateau.
- **source**: border and shell probes 2026-12-13, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:border and shell probe run; the run reported these numbers without delivering an artefact, and no folder in the tree holds its outputs [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 7

### N55

- **outcome**: correlation of a person's wrong-label movement across two disjoint training halves, MLP
- **cohort**: 140 evaluation subjects, 70 matched pairs, two disjoint training halves of the same people
- **denominator**: 140 people
- **estimate**: MLP 0.773
- **interval**: 0.576-0.876
- **note**: Pre-specified test of section 4's fit-level account, and it fails it. Movement is sign_i * (swapped score - correct score) on the held-out third acquisition; fit A trains on every person's mpr-1, fit B on their mpr-2. Interval from 2,000 bootstrap draws resampling matched pairs, seed 20261213. Spearman 0.801.
- **source**: splithalf_movement_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/splithalf_movement_20261213/outputs/splithalf_movement.json
- **paper**: section 4

### N56

- **outcome**: correlation of a person's wrong-label movement across two disjoint training halves, logistic
- **cohort**: 140 evaluation subjects, 70 matched pairs, two disjoint training halves of the same people
- **denominator**: 140 people
- **estimate**: logistic 0.834
- **interval**: 0.762-0.887
- **note**: Same design as N55. Spearman 0.816.
- **source**: splithalf_movement_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/splithalf_movement_20261213/outputs/splithalf_movement.json
- **paper**: section 4

### N57

- **outcome**: correlation of a person's wrong-label movement across two disjoint training halves, nearest centroid
- **cohort**: 140 evaluation subjects, 70 matched pairs, two disjoint training halves of the same people
- **denominator**: 140 people
- **estimate**: nearest centroid 0.834
- **interval**: 0.745-0.899
- **note**: Same design as N55. Spearman 0.839.
- **source**: splithalf_movement_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/splithalf_movement_20261213/outputs/splithalf_movement.json
- **paper**: section 4

### N58

- **outcome**: correlation of a person's wrong-label movement across two disjoint training halves, 5-NN
- **cohort**: 140 evaluation subjects, 70 matched pairs, two disjoint training halves of the same people
- **denominator**: 140 people
- **estimate**: 5-NN 0.749
- **interval**: 0.658-0.823
- **note**: Same design as N55. Spearman 0.727.
- **source**: splithalf_movement_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/splithalf_movement_20261213/outputs/splithalf_movement.json
- **paper**: section 4

### N59

- **outcome**: the two controls that go with the split-half correlations
- **cohort**: 140 evaluation subjects, 70 matched pairs, two disjoint training halves of the same people
- **denominator**: 140 people
- **estimate**: correct arms agree at 0.844, 0.927, 0.918 and 0.979; a pair-preserving permutation of movement under fit B gives -0.035 to 0.025
- **note**: The correct arms share the people and the evaluation scan and see different training halves, so they measure how far the arms agree about people at all; the movement correlations sit just below that. The permutation range is over the four non-degenerate readouts and shows the correlation is not an artefact of the marginals.
- **source**: splithalf_movement_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/splithalf_movement_20261213/outputs/splithalf_movement.json
- **paper**: section 4

### N60

- **outcome**: 1-NN's movement in the split-half design is degenerate
- **cohort**: 140 evaluation subjects, 70 matched pairs, two disjoint training halves of the same people
- **denominator**: 140 people
- **estimate**: movement 1.000 under fit A and 0.993 under fit B
- **note**: Every person moves by 1.000 under fit A, so there is no variation across people and no correlation can be computed. Recorded as degenerate rather than as a zero correlation.
- **source**: splithalf_movement_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/splithalf_movement_20261213/outputs/splithalf_movement.json
- **paper**: section 4

### N61

- **outcome**: gradient-times-input attribution is flat across slice position in our CNN rebuild
- **cohort**: 22,672 held-out slices, 347 subjects, every fourth slice of each series
- **denominator**: 16 sampled positions per series, eight bands
- **estimate**: band shares 0.119 to 0.128 in both splits
- **note**: Pre-specified method. Max-to-min ratio 1.09 at the position level. The model is the audit's reconstruction, not the published CNN; the four cells it produces are 0.8703 and 0.5140 on the slice-random split and 0.6744 and 0.3312 on the patient-grouped one, the same values the cnn_rerun probe recorded for the tree's own rebuild.
- **source**: cnn_saliency_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/cnn_saliency_20261213/outputs/saliency_random.json
- **paper**: section 7

### N62

- **outcome**: occlusion attribution is peaked in the middle of the sampled range, not flat
- **cohort**: 22,672 held-out slices, 347 subjects, every fourth slice of each series
- **denominator**: 16 sampled positions per series, eight bands
- **estimate**: band shares 0.063 to 0.165 on the slice-random split and 0.030 to 0.204 on the patient-grouped split
- **note**: Added after the first method's numbers were visible, and recorded as a later addition rather than as part of the pre-registered design. The reference is a blank 64x64 field, the same for every slice; mean true-class probability 0.6385 against 0.5343 occluded on the slice-random split.
- **source**: cnn_saliency_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/cnn_saliency_20261213/outputs/saliency_random.json
- **paper**: section 7

### N63

- **outcome**: the two attribution methods disagree on the position profile
- **cohort**: 22,672 held-out slices, 347 subjects, every fourth slice of each series
- **denominator**: 16 sampled positions per series, eight bands
- **estimate**: band-share correlation -0.390 on the slice-random split and -0.629 on the patient-grouped split
- **note**: Reported as a disagreement and never averaged. A flat gradient profile beside a peaked occlusion profile is the pattern a saturated softmax produces: the local gradient stops carrying which slice drove the decision while removing the slice still moves the probability. The occlusion profile is the one to read for which levels carry the decision.
- **source**: cnn_saliency_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/cnn_saliency_20261213/outputs/saliency_random.json
- **paper**: section 7

### N64

- **outcome**: the CNN's outputs are not saturated at a corner
- **cohort**: 22,672 held-out slices, 347 subjects, every fourth slice of each series
- **denominator**: 16 sampled positions per series, eight bands
- **estimate**: mean maximum class probability 0.7925 on the slice-random split and 0.7967 on the patient-grouped split; medians 0.8515 and 0.8275; 18.94 per cent and 9.51 per cent of held-out slices above 0.99
- **note**: Measured because a saturated softmax was the obvious account of the flat gradient profile beside the peaked occlusion profile. It fails: most predictions are well short of a corner, so the two methods' disagreement stands unexplained. No mechanism is claimed for the flat gradient profile.
- **source**: cnn_saliency_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/cnn_saliency_20261213/outputs/saliency_random.json
- **paper**: section 7

### N65

- **outcome**: the occlusion peak moves between the two splits
- **cohort**: 22,672 held-out slices, 347 subjects, every fourth slice of each series
- **denominator**: 16 sampled positions per series, eight bands
- **estimate**: peak band 132 to 136 on the slice-random split and 140 to 144 on the patient-grouped split
- **note**: A position effect that depends on the split is a weaker claim than one that does not, so both bands are stated rather than one peak being quoted as shared.
- **source**: cnn_saliency_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/cnn_saliency_20261213/outputs/saliency_random.json
- **paper**: section 7

### N66

- **outcome**: the linear arm's confidence profile, for comparison with the CNN's
- **cohort**: 22,672 held-out slices, 347 subjects; linear arm refitted on the CNN arm's sample
- **denominator**: 16 sampled positions per series
- **estimate**: mean maximum class probability 0.7827 on the slice-random split and 0.7845 on the patient-grouped split; medians 0.8112 and 0.8119; 0.46 and 0.51 per cent of slices above 0.99
- **note**: Refit, not the published run: the tree holds no linear per-slice export, so the linear arm was refitted on the same 22,672 slices and folds at 16 by 16 by 4x4 block average with a multinomial logistic at L2 1e-3. It does not reproduce the published cells, 0.7781 against 0.859 and 0.7695 against 0.755, and the comparison is about the shape of the output distribution rather than the accuracy.
- **source**: cnn_saliency_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/cnn_saliency_20261213/outputs/linear_saturation.json
- **paper**: section 7

### N67

- **outcome**: what the rebuild produces where the published rows quote a cancellation
- **cohort**: the from-scratch CNN arm, rebuilt from the documented recipe on the audit's own machine
- **denominator**: 347 subjects, four CDR classes
- **estimate**: 0.8588 accuracy and 0.4892 balanced accuracy on the slice-random split; accuracy inflation +22.8 points and balanced-accuracy inflation +16.2 points
- **note**: The published rows for this arm are C01, C02, C05, C06 and C07, which quote 0.772 and 0.567, 49 against 50, -0.3 and 28.2 points. The rebuild does not reproduce them, so the cancellation stands unverified rather than refuted. The same rebuild repeated twice more is byte-identical, so the disagreement is between machines and not noise.
- **source**: cnn_rerun_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/cnn_rerun_20261213/results/rerun_cells.json
- **paper**: section 2

### N68

- **outcome**: removing the middle five sampled positions costs more true-class score than removing the lowest five
- **cohort**: 347 grouped-test subjects, 22,672 held-out slices, five of sixteen sampled positions removed
- **denominator**: 347 subjects
- **estimate**: true-class score 0.6245 with the middle five removed, 0.6392 with the lowest five removed, 0.6281 with none removed, 0.6223 with the highest five removed
- **interval**: -0.0216 to -0.0084 on the paired difference
- **note**: EXPLORATORY: the panel is the one that revealed the occlusion peak, so the windows were frozen before the script scored them but not before the peak was seen. Windows frozen at MIDDLE5 = positions 120, 124, 128, 132, 136 and LOW5 = 100, 104, 108, 112, 116, five in each condition; HIGH5 = 144, 148, 152, 156, 160 is carried so the middle is not read as uniquely important, and it costs 0.6223 against the middle's 0.6245. Recomputed on the retained reconstruction research/cnn_arm_rerun_20261214, paired over subjects, 2,000 draws, seed 20261215. The fit research/cnn_saliency_20261213 first scored this on is not retained, so its 0.5811 / 0.5996 / 0.5848 stay in that probe's record and are not quoted here.
- **source**: n69_resample_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/n69_resample_20261215/outputs/n69_resample.json
- **paper**: section 7

### N69

- **outcome**: removal does not move person-level correctness detectably
- **cohort**: 347 grouped-test subjects, 22,672 held-out slices, five of sixteen sampled positions removed
- **denominator**: 347 subjects
- **estimate**: balanced accuracy 0.3173 with the middle five removed, 0.3330 with the lowest five removed, 0.3312 with none removed
- **interval**: -0.0358 to +0.0015 on the paired difference
- **note**: Same design and exploratory status as N68. The interval is the corrected one: patients are resampled inside their own class in both arms within each draw and macro recall is recomputed per draw, 2,000 draws, seed 20261215. The withdrawn interval resampled ordinary correctness indicators over all patients, which weights each class by its frequency; the regression fixture research/n69_resample_20261215/selftest.py pins the difference, since 8 majority and 2 minority patients all predicted majority give accuracy 0.80, macro recall 0.50 and 0.80 from the withdrawn statistic. The corrected interval includes zero, so the position effect sits on the score rather than on person-level correctness. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: n69_resample_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/n69_resample_20261215/outputs/n69_resample.json
- **paper**: section 7

### N70

- **outcome**: where the 5-NN vote change comes from, the person's own training rows or the rest of the gallery
- **cohort**: 140 evaluation subjects, 70 disjoint pairs; the 65 targeted drawn at seed 7
- **denominator**: five neighbours per targeted subject
- **estimate**: one held 5-NN neighbour list over 65 targets and 325 vote slots: recorded labels 102 changed-class votes (0 own, 102 gallery), 65 unrelated controls flipped 97, the 65 targets flipped 224 (130 own, 94 gallery), all 140 evaluation subjects flipped 228 (130 own, 98 gallery); own minus recorded 0.37538 on the 65 swap and 0.38769 on the 140 swap, own minus unrelated 0.39077 and 0.40308; the own rows add 0.400 in both swaps and the gallery supplies -0.02462, -0.00923, -0.0123 and +0.00308 respectively; over all 140 evaluation subjects the movement is 0.4343, own rows 1.9857 votes, gallery 0.1857, an own share of 0.9145 or 91.4 per cent, with every subject holding at least one own row among its five
- **note**: Recomputed, not retained: the 12 December wronglabel tarballs carry per-subject scores and cumulative vote counts but no neighbour identities or ranks, so the arms are recomputed with the tree's own code on the public mirror on one held neighbour list, traced per target with the ordered top six gallery rows, full-precision similarities, self-neighbour flags and each arm's labels. The retained 224 is the 65-target swap, not the 140-swap: the 65-target arm reproduces it exactly while the 140-swap arm gives 228. No target has a tie at the fifth neighbour, so the reconstruction agrees at every step including arm labels. The earlier discrepancy, a recomputation 0.3877 sitting between the retained 0.375 and 0.391, was an arm-identity error in our reading rather than a data problem, which is why the trace exists. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: vote_decomposition_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/vote_decomposition_20261213/outputs/vote_decomposition.json
- **paper**: section 3

### N72

- **outcome**: the accuracy inflation the notebook produces where the published rows quote a cancellation, and whether the balanced-accuracy half is testable on this split
- **cohort**: the starter notebook's own configuration, run unmodified apart from the dataset path, image-level and subject-grouped arms
- **denominator**: 347 subjects, 86,437-slice export, four CDR classes; 53 subjects in the grouped test split
- **estimate**: image level: accuracy 1.0 and balanced accuracy 1.0, recall 1.0 on all four classes; subject grouped: accuracy 0.8302, recall by class 0.0, undefined, 0.9512, 0.5556; accuracy inflation 16.98 points; balanced-accuracy inflation undefined because the grouped test split contains no subject of one of the four classes; the 0.8302 is 83 per cent of the grouped test set by count, which is what accuracy is and not a clinically meaningful share
- **note**: Run on Kaggle from a private copy of the notebook, GPU, no data upload: her five cells byte-identical, one added cell resetting DATA_ROOT for Kaggle's current mount layout. The published minus 0.3 does not reproduce on her own configuration either; the gap is of the same kind and order as the rebuild's plus 22.8 (N67). The undefined recall is a split artefact, not a missing measurement: the grouped test split has no subject of that class. The nan is structural, not a missing measurement: a class's grouped recall is the mean over the test subjects carrying that class, so with none it is the mean of an empty series, and balanced accuracy is the mean over the four recalls. The artefact records only the final aggregation (arm, n_train, n_val, n_test, accuracy, balanced_accuracy, recall_by_class, n_subjects), so no reconstruction can be diverged from it step by step. One of three readings of the same notebook: N77 is the first committed run's log at 0.8679 and 13.21 points and N86 the second's at 0.8491 and 15.09, so the grouped arm is not reproducible run to run.
- **source**: starter_notebook_run_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/pooled_oof_20261213/outputs/historical_results_archive.json
- **paper**: section 2

### N73

- **outcome**: per-class supports and the decomposition of the accuracy gap between the image-level and subject-grouped arms
- **cohort**: the starter notebook's two splits, replayed on the hash-verified 86,437-slice export at the recorded split parameters
- **denominator**: 347 subjects at image level, 53 subjects in the grouped test fold, four CDR classes
- **estimate**: supports 21 mild, 2 moderate, 266 non-demented, 58 very mild; grouped test supports 3, 0, 41, 9; recalls 1.000 against 0.000, 1.000 against absent, 1.000 against 0.9512, 1.000 against 0.5556; contributions by own-arm prevalence 6.05, 0.58, 3.07 and 7.28 points summing to 16.98, which is the artefact's 16.98; holding the image arm's prevalence fixed gives 17.80, the difference being the prevalence term; the replay gives 60505, 12966 and 12966 image-level and 60512, 12627 and 13298 grouped over 242, 52 and 53 subjects
- **note**: Supports are reproduced from the recorded split parameters, not read from the run: the artefact carries accuracy, balanced accuracy, recall by class and subject counts only. The replay reproduces 60505, 12966 and 12966 image-level and 60512, 12627 and 13298 grouped over 242, 52 and 53 subjects, and is identical under the archive's own file order and a sorted order. Exact fold membership remains unverifiable from the artefact. Two moderate subjects over 347 means at most two of five disjoint folds can carry one, so the missing test class is structural. Count read from the named artefact on 2026-12-18.
- **source**: starter_notebook_run_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/pooled_oof_20261213/outputs/historical_results_archive.json
- **paper**: section 2

### N74

- **outcome**: balanced accuracy on the patient-grouped split when every class's recall is computable; stated in the submission's benchmark table as 77.23 per cent accuracy and 29.57 per cent balanced accuracy
- **cohort**: the documented CNN recipe on the every-fourth-slice sample of the hash-verified export, five outer folds over subjects
- **denominator**: 347 patients, each in exactly one outer test fold; supports 266 non-demented, 58 very mild, 21 mild, 2 moderate
- **estimate**: pooled out-of-fold patient balanced accuracy 0.2957 and pooled accuracy 0.7723; pooled recalls 0.9924812030075187, 0.0, 0.19047619047619047 and 0.0; moderate recall 0 over 2; per-fold accuracies 0.7500, 0.7681, 0.7857, 0.7794 and 0.7794 on 72, 69, 70, 68 and 68 patients; rounded as written in the write-up the recalls are 0.9925, 0.0000, 0.1905 and 0.0000
- **note**: The two moderate subjects are placed in outer folds 0 and 2, so no test fold holds both and every fit keeps a moderate in training after the validation fold is carved off. Recalls are computed from confusion counts pooled across the five folds, not averaged across folds: three of the five folds have no moderate in their test set and cannot form a balanced accuracy at all. This is not the published arm's number; it is a like-for-like replacement for a metric that fold cannot produce. Count read from the named artefact on 2026-12-18.
- **source**: pooled_oof_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/pooled_oof_20261213/outputs/pooled.json
- **paper**: section 2

### N75

- **outcome**: the historical within-series retrieval rate and what it depends on
- **cohort**: the hash-verified 86,437-slice export, one series per subject chosen as the numeric minimum of (visit, mpr series)
- **denominator**: 21,167 queries over 347 subjects
- **estimate**: 21,165 hits with self only excluded, 21,154 with the subject's own adjacent stored positions also excluded, and 20,878 for different series of the same visit at matched stored index; zero ties in all three
- **note**: Run with the requester's own script, unmodified, on the export whose sha256 it asserts. Selection and decode were checked against his ordered-path hash de596a5f2fb0eabd9d42e731c8388c2b1aba793e66d6e1df90a5667ecc8df99b and pixel-byte hash 28f3950d317d37be74094736c8c9574dca5a5db8d4d884c47385d80b7539e688, both matching, so the numbers are comparable rather than merely similar. The 258-feature matrix, query IDs, stored gallery membership, neighbour indices and any PCA configuration are missing from the tree.
- **source**: retrieval_1616_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/retrieval_1616_20261213/outputs/his_script_results.json
- **paper**: section 1

### N76

- **outcome**: how far the correct reference sits from the nearest rival, rather than only whether it wins
- **cohort**: nine ON-Harmony people with genuine repeats, 45 same-scanner and 270 cross-scanner queries
- **denominator**: 45 same-scanner and 270 cross-scanner person-queries from nine people
- **estimate**: similarity margin +12.84 with interval [5.64, 19.81], leave-one-person-out +11.10 to +15.41 and never crossing zero; the correct reference beats the best rival by 7.05 in the same condition and loses to it by 5.79 across scanners; three of the nine people carry twelve of the fourteen same-scanner misses, with the modal cross-scanner rival accounting for 0.20 to 0.75 of a person's failures; the subjects carrying them are 14229, 14230 and 16974; five queries per person move a rank-1 rate in steps of 0.2
- **interval**: [5.64, 19.81], person-level bootstrap 10,000 draws seed 7
- **note**: A positive margin with one reference per person is exactly a rank-1 hit, so the margin and the rank-1 drop are the same contrast on two scales and not independent evidence; the text says so where the number appears. The margin's value is resolution the rate cannot have, since five queries per person move a rank-1 rate in steps of 0.2.
- **source**: onharmony_margin_20261213, external
- **checkable here**: yes
- **provenance**: no artefact in repo: the per-query table and both scripts are in the strategy agent's /downloads/prereg/scanner/onharmony/, with onharmony-margin-results.md as the write-up of record; not in this tree
- **paper**: section 5

### N77

- **outcome**: the accuracy inflation the notebook produces, read from the log of its own committed version
- **cohort**: the Kaggle export, 347 subjects, the notebook's own split at SEED 0
- **denominator**: 347 subjects at image level, 53 at subject level
- **estimate**: image level: accuracy 1.0 and balanced accuracy 1.0, recall 1.0 on all four classes; subject grouped: accuracy 0.8679, recall by class 0.3333, undefined, 0.9756, 0.5556; accuracy inflation 13.21 points. One of three readings of the same notebook, against N72's 16.98 and N86's 15.09: the three agree on the whole image-level arm and on every split size, and differ only in the grouped arm
- **note**: Read from the committed version's own log, which prints each arm's results line. N72 carries the console transcription of the same run. A second committed run (N86) gives 0.8491 and 15.09 points, so the question the second run was started to settle is settled the other way: the grouped arm is not reproducible run to run at about four points, and neither reading was a transcription error. The image-level arm and every split size are identical across the three runs. Count read from the named artefact on 2026-12-18.
- **source**: kaggle_notebookab8fa5af0c_v1, regenerated
- **checkable here**: yes
- **provenance**: path:research/pooled_oof_20261213/outputs/kaggle_version1_results.json
- **paper**: section 2

### N78

- **outcome**: the usable composition of the ds008792 release, and why 49 pairs are dropped
- **cohort**: OpenNeuro ds008792, 126 paired participants, 77 usable
- **denominator**: 77 usable participants
- **estimate**: 126 paired participants pulled; 77 usable after dropping 49 whose Olomouc sessions run a different sequence, transverse with a 1.17 s inversion time and 0.9 mm slices against sagittal at 0.90 s and 1.0 mm; the sequence of each session named from the 252 DICOM sidecars rather than inferred
- **note**: A public four-scanner test-retest release that carries one scanner on a different sequence: the same provenance point the document makes elsewhere, in a second release. Numbers reported by the ds008792 run; no artefact in this tree.
- **source**: ds008792_pairs_2026-12-13, external
- **checkable here**: yes
- **provenance**: no artefact in repo: the ds008792 paired-participant run of 2026-12-13; its outputs are not in this tree, so the row exists only in the delivery record [no artefact can exist: the run's own outputs were never delivered]
- **paper**: section 4

### N79

- **outcome**: the same-model different-unit identity margin within the 77 usable pairs
- **cohort**: OpenNeuro ds008792, 126 paired participants, 77 usable
- **denominator**: 77 usable participants
- **estimate**: margin +0.115 with a 95 per cent interval of +0.040 to +0.187; rank-1 in both directions 56.1 per cent on 41 people
- **note**: A squared distance on its own scale, not comparable with the ON-Harmony similarity margin, which is bounded. No combined figure is quoted.
- **source**: ds008792_pairs_2026-12-13, external
- **checkable here**: yes
- **provenance**: no artefact in repo: the ds008792 paired-participant run of 2026-12-13; its outputs are not in this tree, so the row exists only in the delivery record [no artefact can exist: the run's own outputs were never delivered]
- **paper**: section 4

### N80

- **outcome**: the cross-vendor margin, the pooled margin, and the pre-registered neighbourhood
- **cohort**: OpenNeuro ds008792, 126 paired participants, 77 usable
- **denominator**: 77 usable participants
- **estimate**: Prisma against Cima.X -0.020 with an interval of -0.096 to +0.056 on 36 participants, which straddles zero; pooled across the 77 the margin is +0.052; K = 50 is the primary analysis by pre-registration and 20 and 100 are sensitivity only
- **note**: The cross-vendor comparison does not resolve a direction at this sample size, and the pooled figure is reported as a pooled figure rather than as a third test.
- **source**: ds008792_pairs_2026-12-13, external
- **checkable here**: yes
- **provenance**: no artefact in repo: the ds008792 paired-participant run of 2026-12-13; its outputs are not in this tree, so the row exists only in the delivery record [no artefact can exist: the run's own outputs were never delivered]
- **paper**: section 4

### N81

- **outcome**: mask-only attribution control, own minus donor effect, zero fill, participant level
- **cohort**: the Kaggle export, 86,437 slices in 347 subjects, the 258-feature linear instrument
- **denominator**: 347 subjects, resampled over participants
- **estimate**: own-mask effect 0.7559 against donor 0.7522, a difference of +0.00372 with a 95 per cent interval of +0.00138 to +0.00642, which excludes zero in the own-greater direction; the own-mask effect does not clear the random-mask 97.5th percentile of 1.2719
- **note**: Sealed 2026-12-12 22:31:58 before any mask was applied. Excludes zero and does not clear the null floor, which is the third branch of the sealed rule.
- **source**: mask_control_sealed_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/mask_control_sealed_20261213/results/sealed_out.json
- **paper**: section 7

### N82

- **outcome**: mask-only attribution control, own minus donor effect, blur fill, participant level
- **cohort**: the Kaggle export, 86,437 slices in 347 subjects, the 258-feature linear instrument
- **denominator**: 347 subjects, resampled over participants
- **estimate**: own-mask effect 0.6277 against donor 0.3911, a difference of +0.23653 with a 95 per cent interval of +0.19700 to +0.27710, which excludes zero in the own-greater direction; the own-mask effect does not clear the random-mask 97.5th percentile of 0.7785
- **note**: Same run as N81. The larger effect in this fill still does not clear its own floor.
- **source**: mask_control_sealed_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/mask_control_sealed_20261213/results/sealed_out.json
- **paper**: section 7

### N83

- **outcome**: mask-only attribution control, verdict against the pre-registered null floor
- **cohort**: the Kaggle export, 86,437 slices in 347 subjects, the 258-feature linear instrument
- **denominator**: 347 subjects, resampled over participants
- **estimate**: the sealed decision rule returns MIXED: the own-mask effects, 0.7559 under zero fill and 0.6277 under blur, do not clear their random-mask 97.5th percentiles, 1.2719 and 0.7785, so the mask carries some information but not more than an arbitrary mask of the same area does, and no attribution claim is made
- **note**: The row the write-up cites as a stated limit. A first pass resampled slices; its narrower intervals are kept only as results/sealed_out_slice_level_superseded.json and are never quoted.
- **source**: mask_control_sealed_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/mask_control_sealed_20261213/results/sealed_out.json
- **paper**: section 7

### N84

- **outcome**: mean changed-class vote fraction over ranks 1 to 5
- **cohort**: 65 targeted subjects, the 140-swap arm
- **denominator**: 325 votes, 65 subjects at 5 ranks
- **estimate**: 0.702
- **note**: 228 of the 325 votes in the 140-swap arm; the 65-swap arm gives 0.689. From the delivered per-rank vote table, recorded in the committed vote_fractions.json, which is the file the neighbour-replay canvas names. Not adoption: adoption is the per-subject decision, 1.000 at 1-NN on the targeted subjects (N15).
- **source**: path3 wrong-label vote table, delivered archive, derived
- **checkable here**: no
- **provenance**: path:experiments/03_wrong_label_adoption/vote_fractions.json
- **paper**: section 3

### N85

- **outcome**: wrong-label adoption at k = 4
- **cohort**: 65 targeted subjects
- **denominator**: 65 subjects
- **estimate**: 0.600
- **note**: 39 subjects adopt and 26 tie of the 65 at k = 4; k = 1 to 3 are 1.000 (N15) and k = 5 is 0.7538 (N19). From docs/interactive/vote_trace.json, the file the interactive and the neighbour-replay canvas both read, which prints this number in its k = 4 column.
- **source**: interactive vote trace, derived
- **checkable here**: no
- **provenance**: path:docs/interactive/vote_trace.json
- **paper**: section 3

### N86

- **outcome**: the accuracy inflation the notebook produces, read from the log of its second committed version
- **cohort**: the Kaggle export, 347 subjects, the notebook's own split at SEED 0
- **denominator**: 347 subjects at image level, 53 at subject level
- **estimate**: image level: accuracy 1.0 and balanced accuracy 1.0, recall 1.0 on all four classes; subject grouped: accuracy 0.8491, recall by class 0.3333, undefined, 0.9756, 0.4444; accuracy inflation 15.09 points. The third reading of the same notebook, against N72's 16.98 and N77's 13.21, from a run with the same code, settings and inputs on the same accelerator, 1.89 points below N77's grouped accuracy and 1.89 points above its inflation
- **note**: Read from the version's own page: '3521.2 second run - successful', 58m 41s on GPU T4 x2, the same accelerator as N77. Three committed runs of this code now give 16.98 (N72, the console transcription of the first), 13.21 (N77, that run's own committed log) and 15.09 (this one), with the image-level arm and every split size identical in all three, so the spread sits in the grouped arm and is a property of the arm rather than of how it was executed: this repository's box was measured deterministic first, the same fold run three times from an empty state giving byte-identical per-slice probabilities. Inflation is positive in all three runs and no run shows the published minus 0.3. Count read from the named artefact on 2026-12-18.
- **source**: kaggle_notebookab8fa5af0c_v2, regenerated
- **checkable here**: yes
- **provenance**: path:research/pooled_oof_20261213/outputs/kaggle_version2_results.json
- **paper**: section 2

### N89

- **outcome**: realised subject overlap between a fold and its training set, naive split against grouped
- **cohort**: the Kaggle 2D slice export, 347 subjects, 86,437 slices
- **denominator**: 347 subjects, 5 folds, seed 20261212
- **estimate**: 347 of 347 subjects share at least one slice with their own fold's training set under the slice-random split, and 0 of 347 under the subject-grouped split
- **note**: Replayed by research/split_replay_20261213 with scripts/make_splits.py at seed 20261212 on the hash-verified export, zip sha256 441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0, whose output prints the maximum subjects shared between a fold and its training set: 347 for the naive split and 0 for grouping. The 127 that README.md, docs/evaluation.md and two run_spec files carried is the 205-subject official-release rebuild's number, experiments/11, where the same script gives 127 of 205; it was never this panel's, and it was stated in five places and entered in no row until now.
- **source**: split_replay_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/split_replay_20261213/outputs/split_replay.json
- **paper**: section 1

### N90

- **outcome**: accuracy and balanced accuracy, patient-grouped split, and the McNemar pair between the two splits, from-scratch CNN rerun
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 subjects, four CDR classes
- **denominator**: 347 subjects
- **estimate**: 0.6311 accuracy and 0.3272 balanced accuracy under patient grouping; 105 subjects right under slice-random alone against 26 under patient-grouped alone, exact McNemar p 1.9e-12
- **interval**: 0.5793-0.6830 accuracy, 0.2944-0.4584 balanced accuracy
- **note**: The grouped side of the rerun that C01 and C02 record, and the pair docs/WORK.md quotes when it says the CNN arm does not reproduce. Ten fits, 2 arms x 5 folds, 3 epochs, torch seed 1234, the documented recipe. The paired comparison is over the same 347 subjects scored two ways: 105 right under the slice-random split alone, 26 right under patient grouping alone. The tree's own rebuild gives a different pair on the same recipe (0.6744 / 0.3312, McNemar 84 vs 16), which is recorded in C01 and C02 and is a separate row's business, not this one's.
- **source**: cnn_rerun_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/cnn_rerun_20261213/results/rerun_cells.json
- **paper**: section 1

### N91

- **outcome**: share of held-out cases where a gradient-based attribution readout recovered the training scan that drives the prediction
- **cohort**: the attribution panels the AI-use section names: a near-duplicate panel and a distinct-donor panel
- **denominator**: not recorded anywhere in the repository
- **estimate**: TracIn 0.474 and linear influence 0.517 on the near-duplicate panel, 0.500 and 0.440 on the distinct-donor panel; the representer 0.931 on the distinct-donor panel
- **note**: The AI-use section's third case, and the reason this row exists: the numbers stood in README prose with nothing behind them. No script, output file, run record or probe in the repository produces any of the five, and docs/ai-use.md does not carry them, so README.md is their only statement in the tree. They are readouts an assistant reported during the project, which is what the section is about, but a reader cannot check them and the row says so rather than letting them pass as results. If the run is ever found, this row takes its path and the checkable flag flips.
- **source**: quoted
- **checkable here**: no
- **provenance**: no artefact in repo:the attribution readouts were reported during the project and never delivered; no script, output file or run record in the repository produces any of the five numbers [no artefact can exist: nothing of the run was kept]
- **paper**: section 1

### N92

- **outcome**: how the same predictions score differently per slice and per person
- **cohort**: a worked example with invented probabilities, not a subject from the cohort
- **denominator**: one invented subject, three invented slices
- **estimate**: slice probabilities 0.70 / 0.20 / 0.09 / 0.01 for the first slice and a mean of 0.4833 / 0.3500 / 0.1567 / 0.0100, giving 0.333 slice-scored and 1.0 person-scored
- **note**: The worked example in docs/evaluation.md, which shows why the person metric is not the slice metric with a coarser denominator. The probabilities are invented for the arithmetic; they are not a subject's scores, and no per-subject scores ship. The section says so in the same sentence as the numbers. The row is here so the numbers sit in the table as illustrative rather than in prose as if measured. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: derived
- **checkable here**: no
- **provenance**: no artefact in repo:the probabilities are illustrative by construction, invented to show the arithmetic of the two denominators; no per-subject scores ship [no artefact can exist: the numbers are invented for the example]
- **paper**: section 1

### I01

- **outcome**: 1-NN recovers the person from the other acquisition
- **cohort**: Official OASIS-1 release, 20 held-out MR2 subjects, labels destroyed
- **denominator**: 20 held-out people
- **estimate**: 1.000
- **interval**: 20 of 20; Clopper-Pearson lower bound 0.861
- **note**: A forty-cell sweep over the four undocumented choices, declared before the run, none of which reaches the published values, so the row is uncheckable from the record rather than contradicted. The largest lever is which MR2 acquisition is the probe, which moves 1-NN between 0.70 and 0.88, and a gallery of one scan against four moves it 0.88 against 0.70 to 0.85. Rerun as research/cross_session_identity_20261213, on the protocol this row describes rather than the two-alternative task the older sweep above implements: shuffled binary label over the 20 test-retest subjects, gallery MR1, probe MR2, 25 seeds. 1-NN is 20 of 20 on the release's skull-stripped, atlas-registered t88 volume, which is the masked brain-only input the write-up names. On the raw volume and on the threshold-masked raw volume the best cell is 0.778, so the 1.000 is a property of the registered input and not of the readout alone.
- **source**: identity_cross_session_2026-12-12, regenerated
- **checkable here**: yes
- **provenance**: path:research/cross_session_identity_20261213/outputs/identity_grid.json
- **paper**: section 5

### I02

- **outcome**: MLP recovers the person from the other acquisition
- **cohort**: Official OASIS-1 release, 20 held-out MR2 subjects, labels destroyed
- **denominator**: 20 held-out people
- **estimate**: 1.000
- **interval**: across seeds
- **note**: A forty-cell sweep over the four undocumented choices, declared before the run, none of which reaches the published values, so the row is uncheckable from the record rather than contradicted. The best cell over the whole grid is 1-NN 0.88 and MLP 0.84 against 1.000 and 1.000 published, and no cell has both. Rerun as research/cross_session_identity_20261213: MLP-256 is 20 of 20, the same cell as I01. No combination of the three swept choices gives all four arm-A values together: the grid reproduces the two 1.000 readouts and not the centroid or the logistic.
- **source**: identity_cross_session_2026-12-12, regenerated
- **checkable here**: yes
- **provenance**: path:research/cross_session_identity_20261213/outputs/identity_grid.json
- **paper**: section 5

### I03

- **outcome**: nearest centroid recovers the person
- **cohort**: Official OASIS-1 release, 20 held-out MR2 subjects, labels destroyed
- **denominator**: 20 held-out people
- **estimate**: 0.700
- **interval**: across seeds
- **note**: A forty-cell sweep over the four undocumented choices, declared before the run, none of which reaches the published values, so the row is uncheckable from the record rather than contradicted. The brain-only mask moves nothing beyond about 0.02 with a one-scan gallery, and up to 0.12 for 1-NN and 0.23 for the MLP with four scans, where it is the largest lever and still leaves the best cell at 0.84, short of 1.000. Rerun as research/cross_session_identity_20261213 gives 1.000 against the published 0.700. That is above, not below, and it is not a finding that the published number is wrong: 0.700 sits below what a centroid fitted on these twenty people's own gallery rows produces, which points at the published centroid having been fitted on the wider 205-panel array and applied to the twenty. That variant was not run, because its feature array is held outside this tree, so the row keeps its published number and reads as not what a fit on these twenty produces, with the fitting population the likely explanation.
- **source**: identity_cross_session_2026-12-12, quoted with a recorded partial rerun
- **checkable here**: no
- **provenance**: path:research/cross_session_identity_20261213/outputs/identity_grid.json
- **paper**: section 5

### I04

- **outcome**: logistic regression recovers the person
- **cohort**: Official OASIS-1 release, 20 held-out MR2 subjects, labels destroyed
- **denominator**: 20 held-out people
- **estimate**: 0.758
- **interval**: across seeds
- **note**: A forty-cell sweep over the four undocumented choices, declared before the run, none of which reaches the published values, so the row is uncheckable from the record rather than contradicted. The brain-only mask moves nothing beyond about 0.02 with a one-scan gallery, and up to 0.12 for 1-NN and 0.23 for the MLP with four scans, where it is the largest lever and still leaves the best cell at 0.84, short of 1.000. The same/different pair formulation collapses logistic to exactly 0.500 in all twenty of its cells, which is degenerate rather than chance and is not evidence in either direction. Rerun as research/cross_session_identity_20261213 gives 1.000 against the published 0.758, the same reading as I03: the published number is below what a logistic fit on the twenty produces, which points at a fit on the wider 205-panel array, and that variant is not in this tree. The row keeps its published number and is recorded as not what a fit on these twenty produces, not as a number shown wrong.
- **source**: identity_cross_session_2026-12-12, quoted with a recorded partial rerun
- **checkable here**: no
- **provenance**: path:research/cross_session_identity_20261213/outputs/identity_grid.json
- **paper**: section 5

### I05

- **outcome**: chance
- **cohort**: Official OASIS-1 release, 20 held-out MR2 subjects, labels destroyed
- **denominator**: 20 held-out people
- **estimate**: 0.500
- **interval**: exact
- **note**: A forty-cell sweep over the four undocumented choices, declared before the run, none of which reaches the published values, so the row is uncheckable from the record rather than contradicted. Five seeds per cell. Rerun as research/cross_session_identity_20261213 reproduces 0.500: chance by construction, since the label is binary and balanced and a constant predictor scores 0.500.
- **source**: identity_cross_session_2026-12-12, regenerated
- **checkable here**: yes
- **provenance**: path:research/cross_session_identity_20261213/outputs/identity_grid.json
- **paper**: section 5

### D01

- **outcome**: cohort definition
- **cohort**: ds004856 wave 1
- **denominator**: 162 people
- **estimate**: 162 cognitively normal people aged 60 to 89, MMSE 26 to 30, one 3T Philips Achieva, mean rescan interval 3.86 years (2.51 to 5.07), 58 male and 104 female
- **note**: Spec hashed before any number existed.
- **source**: Dallas Lifespan Brain Study, OpenNeuro ds004856 (not in the delivered files), cohort
- **checkable here**: no
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D02

- **outcome**: rank-1 identity recovery
- **cohort**: ds004856, wave 1 to wave 2
- **denominator**: 162 people
- **estimate**: 49 of 162 = 0.3025; 91 of 162 inside the top ten
- **interval**: [0.2329, 0.3795] Clopper-Pearson; chance 0.0062
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. extract2.py buffers its QC line, so an interrupted run can silently drop a volume and shrink the cohort from 162 to 147; the package documents the recovery, which is to delete the feature files with no QC line and re-run that stage. Median rank 6; 91 of 162 inside the top ten.
- **source**: dallas_rerun_2026-12-12, outputs/e1e2_summary.json, outputs/rank1_w1w2.csv, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D03

- **outcome**: same-person against different-person cosine
- **cohort**: ds004856, wave 1 to wave 2
- **denominator**: 162 people
- **estimate**: 0.434 against 0.168
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash.
- **source**: dallas_rerun_2026-12-12, outputs/e5_summary.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D04

- **outcome**: rank-1 identity recovery
- **cohort**: ds004856, wave 1 to wave 3
- **denominator**: 88 people
- **estimate**: 29 of 88 = 0.3295
- **interval**: [0.2330, 0.4379]; chance 1/88
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. extract2.py buffers its QC line, so an interrupted run can silently drop a volume and shrink the cohort from 162 to 147; the package documents the recovery, which is to delete the feature files with no QC line and re-run that stage. Median rank 9.
- **source**: dallas_rerun_2026-12-12, outputs/e1e2_summary.json, outputs/rank1_w1w3.csv, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D05

- **outcome**: rescan interval against success
- **cohort**: ds004856
- **denominator**: 162 people
- **estimate**: rho 0.015 at p 0.85 over four years; 0.076 at p 0.48 over eight
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash.
- **source**: dallas_rerun_2026-12-12, outputs/e5_summary.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D06

- **outcome**: arm A, arm B and derangement across 25 seeds
- **cohort**: ds004856, shuffled-label control
- **denominator**: 25 seeds, 1000-1024
- **estimate**: arm A 0.566 to 0.629; arm B 0.487 to 0.500; derangement 0.490 to 0.503
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash.
- **source**: dallas_rerun_2026-12-12, outputs/e3_w1w2.json, outputs/shuffled_w1w2.csv, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D07

- **outcome**: identity readouts, correct counts
- **cohort**: ds004856, wave 1 to wave 2
- **denominator**: 162 people
- **estimate**: 1-NN 32, 5-NN 17, nearest centroid 32, logistic 52, MLP-256 51
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. Counts read from the artefact's k and n fields on 2026-12-18.
- **source**: dallas_rerun_2026-12-12, outputs/readouts_w1w2.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D08

- **outcome**: the substitution against OASIS
- **cohort**: ds004856 preprocessing
- **estimate**: whole-head arm, 12-parameter affine to a cohort template, no skull stripping; same physical 4 mm resolution; 100,672 dimensions against 56,980
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash.
- **source**: dallas_rerun_2026-12-12, outputs/prep_meta.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D09

- **outcome**: rank-1 identity recovery, T1 gallery against T2 query
- **cohort**: ds004856, same visit, 162 people
- **denominator**: 162 people
- **estimate**: 10 of 162 = 0.0617
- **interval**: [0.030, 0.111]; chance 0.0062
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. The T2 registration NCC here runs 0.741 to 0.944 with median 0.900 against the published 0.741 to 0.987 with the same median: same minimum, same median, same zero exclusions, so one or two volumes landed in a different optimum and no QC decision or row changed. mklist_t2.py and mkmanifest_t2.py had to be added, because the tree shipped T1-only versions though prep_t2 and extract1_t2 consume both.
- **source**: dallas_rerun_2026-12-12, outputs/T2_arm2_2P.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D10

- **outcome**: rank-1 identity recovery after standardising the 120 PCA scores per modality
- **cohort**: ds004856, same visit, 162 people
- **denominator**: 162 people
- **estimate**: 9 of 162 = 0.0556
- **interval**: [0.026, 0.103]
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. The T2 registration NCC here runs 0.741 to 0.944 with median 0.900 against the published 0.741 to 0.987 with the same median: same minimum, same median, same zero exclusions, so one or two volumes landed in a different optimum and no QC decision or row changed.
- **source**: dallas_rerun_2026-12-12, outputs/T2_arm2_2S.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D11

- **outcome**: arm A, arm B and derangement
- **cohort**: shuffled-label controls, T1-against-T2 arm
- **estimate**: arm A 0.513 to 0.518; arm B 0.486 to 0.491; derangement 0.484 to 0.503
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. The T2 registration NCC here runs 0.741 to 0.944 with median 0.900 against the published 0.741 to 0.987 with the same median: same minimum, same median, same zero exclusions, so one or two volumes landed in a different optimum and no QC decision or row changed.
- **source**: dallas_rerun_2026-12-12, outputs/T2_arm2_2P.json, outputs/T2_arm2_2S.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D12

- **outcome**: the three limits declared before the run
- **cohort**: T1-against-T2 arm
- **estimate**: T2 carries weaker grey-white contrast than T1, so this is a T1-versus-T2 test rather than a clean anatomy-versus-contrast test; the two modalities are aligned to their own templates, so residual registration error sits inside the number; the T2 arm runs 85 components against the T1 arm's 120, an asymmetry left uncorrected because correcting it would mean recomputing the T1 space
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. The three limits are the declarations as shipped in code/SPEC_T2.md, so there is nothing to recompute.
- **source**: dallas_rerun_2026-12-12, code/SPEC_T2.md, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D13

- **outcome**: scope of the claim the arm supports
- **cohort**: this document
- **estimate**: identity leakage within a single-modality benchmark; the arm is the mechanism result on how much of the signal is anatomy and how much is acquisition
- **note**: The arm does not extend the claim across modalities.
- **source**: scope
- **checkable here**: no
- **provenance**: path:docs/writeup.md
- **paper**: section 5

### D14

- **outcome**: rank-1 identity recovery, eight years and a change of scanner
- **cohort**: ds004856, T2 gallery against T2 query, 86 people
- **denominator**: 86 people
- **estimate**: 35 of 86 = 0.4070
- **interval**: [0.302, 0.518]; chance 0.0116
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. The T2 registration NCC here runs 0.741 to 0.944 with median 0.900 against the published 0.741 to 0.987 with the same median: same minimum, same median, same zero exclusions, so one or two volumes landed in a different optimum and no QC decision or row changed.
- **source**: dallas_rerun_2026-12-12, outputs/T2_arm1.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D15

- **outcome**: readouts, T1 gallery against T2 query
- **cohort**: ds004856, same visit, 162 people
- **denominator**: 162 people
- **estimate**: 1-NN 9, nearest centroid 9, logistic 10, MLP 7, 5-NN 5
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. The T2 registration NCC here runs 0.741 to 0.944 with median 0.900 against the published 0.741 to 0.987 with the same median: same minimum, same median, same zero exclusions, so one or two volumes landed in a different optimum and no QC decision or row changed.
- **source**: dallas_rerun_2026-12-12, outputs/T2_arm2_2P.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D16

- **outcome**: readouts, eight years
- **cohort**: ds004856, T2 gallery against T2 query, 86 people
- **denominator**: 86 people
- **estimate**: 1-NN 35, nearest centroid 35, logistic 35, MLP 34, 5-NN 10
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. The T2 registration NCC here runs 0.741 to 0.944 with median 0.900 against the published 0.741 to 0.987 with the same median: same minimum, same median, same zero exclusions, so one or two volumes landed in a different optimum and no QC decision or row changed.
- **source**: dallas_rerun_2026-12-12, outputs/T2_arm1.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D17

- **outcome**: arm A, arm B and derangement
- **cohort**: shuffled-label controls, T2-against-T2 arm
- **estimate**: arm A 0.623 to 0.690; arm B 0.479 to 0.499; deranged 0.494 to 0.507
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. The T2 registration NCC here runs 0.741 to 0.944 with median 0.900 against the published 0.741 to 0.987 with the same median: same minimum, same median, same zero exclusions, so one or two volumes landed in a different optimum and no QC decision or row changed.
- **source**: dallas_rerun_2026-12-12, outputs/T2_arm1.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D18

- **outcome**: rank-1 recovery, T2 eight years against T1 four years and T1 eight years
- **cohort**: ds004856, matched gallery size of 86 people
- **denominator**: 86 people each
- **estimate**: T2 eight years 35 of 86 = 0.407; T1 four years 35 of 86 = 0.407; T1 eight years 29 of 86 = 0.337
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. The T2 registration NCC here runs 0.741 to 0.944 with median 0.900 against the published 0.741 to 0.987 with the same median: same minimum, same median, same zero exclusions, so one or two volumes landed in a different optimum and no QC decision or row changed.
- **source**: dallas_rerun_2026-12-12, outputs/matched86.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D19

- **outcome**: scanner and coil across the three epochs
- **cohort**: ds004856 acquisition
- **estimate**: Park et al., Scientific Data, 2025, doi 10.1038/s41597-025-04847-7: epochs 1 and 2 on one 3 T Philips Achieva with an 8-channel head coil at UT Southwestern; epoch 3 on a newer 3 T Achieva with the same imaging parameters and the original 8-channel head coil retained
- **note**: So both eight-year arms cross a change of scanner as well as the interval.
- **source**: publication, MRI Data acquisition section, read 12 December 2026, citation
- **checkable here**: yes
- **provenance**: quoted:Park et al., Scientific Data 2025, doi 10.1038/s41597-025-04847-7 | MRI Data acquisition section, read 12 December 2026
- **paper**: section 5

### D20

- **outcome**: component counts
- **cohort**: T2 and T1 arms
- **estimate**: 85 components in the T2 arm against 120 in the T1 arm
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash.
- **source**: dallas_rerun_2026-12-12, outputs/prep_t2_meta.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D21

- **outcome**: range of rank-1 recovery across the two eight-year arms
- **cohort**: within-modality identity recovery over eight years
- **estimate**: 0.34 to 0.41
- **note**: Regenerated by the dallas_rerun_2026-12-12 run package; regenerate.sh from an empty data root reproduced all 31 recorded outputs bit-for-bit and all 660 input volumes hash-for-hash. The T2 registration NCC here runs 0.741 to 0.944 with median 0.900 against the published 0.741 to 0.987 with the same median: same minimum, same median, same zero exclusions, so one or two volumes landed in a different optimum and no QC decision or row changed.
- **source**: dallas_rerun_2026-12-12, outputs/T2_arm1.json, outputs/matched86.json, regenerated
- **checkable here**: yes
- **provenance**: archive:dallas_rerun_2026-12-12
- **paper**: section 5

### D22

- **outcome**: per-slice intensity maxima, and the scaling rules they exclude
- **cohort**: OASIS-1, subject the audited subject
- **denominator**: 61 slices per volume on the audited subject; 183 JPEGs packed for that subject
- **estimate**: per-slice maxima 221 to 255, with 11 to 13 of 61 slices pinned at 255
- **note**: Rules out both a single global intensity map and a per-slice max-to-255 rule. The native-RAW rebuild is a separate confirmation from the release side and has not landed; this row does not rest on it.
- **source**: oasis_export_maxima_20261213, regenerated
- **checkable here**: yes
- **provenance**: path:research/oasis_export_maxima_20261213/outputs/slice_maxima.json
- **paper**: section 4

### D23

- **outcome**: what the full-frame transfer figure includes
- **cohort**: the full-frame representation
- **estimate**: an acquisition-level brightness and contrast factor that per-feature standardisation does not cancel, since standardisation runs per feature across subjects; per-acquisition scaling rather than a common intensity scale across acquisitions
- **note**: Not quantified, because its size has not been measured. The brain-interior arm shares the same scaling, so the two arms remain comparable to each other. A second, independent reason brain-interior is the primary reading.
- **source**: derived
- **checkable here**: no
- **provenance**: path:docs/writeup.md
- **paper**: section 4

### O01

- **outcome**: accuracy, naive slice split
- **cohort**: Official OASIS-1 release, acquisition-level MLP, 205 subjects at CDR 0 or 0.5, binary; rebuilt cells
- **denominator**: 205 subjects
- **estimate**: 0.9951
- **interval**: [0.9854, 1.0000]
- **note**: On this release accuracy does not go blind. The sample row is one raw acquisition, aggregated to the subject by averaging probabilities and taking the argmax; "slice-level" was the pipeline's inherited name for folds dealt per sample row. The unit is established from the model column (mlp-3d) and the documented feature chain, not from the original sample table, because that run's code was never delivered. Replaces the published 0.937 quoted from official_mlp_20261212, a run package that was never delivered and could not be recovered; the estimate and the count here are the in-tree rebuild's, artefact sha256 7cd7d83e9e599dded72271ed57b0224aafb4a41224041019f802ba0613aa21fc.
- **source**: official_mlp_20261212 rebuild archive (metrics.json, manifest.json, checksums.sha256, both prediction exports), regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 2

### O02

- **outcome**: balanced accuracy, naive slice split
- **cohort**: Official OASIS-1 release, acquisition-level MLP, 205 subjects at CDR 0 or 0.5, binary; rebuilt cells
- **denominator**: 205 subjects
- **estimate**: 0.9929
- **interval**: [0.9766, 1.0000]
- **note**: The sample row is one raw acquisition, aggregated to the subject by averaging probabilities and taking the argmax; "slice-level" was the pipeline's inherited name for folds dealt per sample row. The unit is established from the model column (mlp-3d) and the documented feature chain, not from the original sample table, because that run's code was never delivered. Replaces the published 0.924 quoted from official_mlp_20261212, a run package that was never delivered and could not be recovered; the estimate and the count here are the in-tree rebuild's, artefact sha256 7cd7d83e9e599dded72271ed57b0224aafb4a41224041019f802ba0613aa21fc.
- **source**: official_mlp_20261212 rebuild archive (metrics.json, manifest.json, checksums.sha256, both prediction exports), regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 2

### O03

- **outcome**: accuracy, patient-grouped split
- **cohort**: Official OASIS-1 release, acquisition-level MLP, 205 subjects at CDR 0 or 0.5, binary; rebuilt cells
- **denominator**: 205 subjects
- **estimate**: 0.6488
- **interval**: [0.5805, 0.7122]
- **note**: 33 accuracy points lost. The sample row is one raw acquisition, aggregated to the subject by averaging probabilities and taking the argmax; "slice-level" was the pipeline's inherited name for folds dealt per sample row. The unit is established from the model column (mlp-3d) and the documented feature chain, not from the original sample table, because that run's code was never delivered. Replaces the published 0.607 quoted from official_mlp_20261212, a run package that was never delivered and could not be recovered; the estimate and the count here are the in-tree rebuild's, artefact sha256 7cd7d83e9e599dded72271ed57b0224aafb4a41224041019f802ba0613aa21fc.
- **source**: official_mlp_20261212 rebuild archive (metrics.json, manifest.json, checksums.sha256, both prediction exports), regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 2

### O04

- **outcome**: balanced accuracy, patient-grouped split
- **cohort**: Official OASIS-1 release, acquisition-level MLP, 205 subjects at CDR 0 or 0.5, binary; rebuilt cells
- **denominator**: 205 subjects
- **estimate**: 0.5820
- **interval**: [0.5166, 0.6485]
- **note**: 38 balanced-accuracy points lost. The sample row is one raw acquisition, aggregated to the subject by averaging probabilities and taking the argmax; "slice-level" was the pipeline's inherited name for folds dealt per sample row. The unit is established from the model column (mlp-3d) and the documented feature chain, not from the original sample table, because that run's code was never delivered. Replaces the published 0.549 quoted from official_mlp_20261212, a run package that was never delivered and could not be recovered; the estimate and the count here are the in-tree rebuild's, artefact sha256 7cd7d83e9e599dded72271ed57b0224aafb4a41224041019f802ba0613aa21fc.
- **source**: official_mlp_20261212 rebuild archive (metrics.json, manifest.json, checksums.sha256, both prediction exports), regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 2

### O05

- **outcome**: per-class recall, patient-grouped split
- **cohort**: Official OASIS-1 release, acquisition-level MLP, 205 subjects at CDR 0 or 0.5, binary; rebuilt cells
- **denominator**: 205 subjects
- **estimate**: naive control 1.0000 and impaired 0.9857; grouped control 0.7926 and 0.3714
- **interval**: none reported
- **note**: Naive split recalls 0.967 and 0.881. The sample row is one raw acquisition, aggregated to the subject by averaging probabilities and taking the argmax; "slice-level" was the pipeline's inherited name for folds dealt per sample row. The unit is established from the model column (mlp-3d) and the documented feature chain, not from the original sample table, because that run's code was never delivered. Replaces the published control 0.733, impaired 0.364 quoted from official_mlp_20261212, a run package that was never delivered and could not be recovered; the estimate and the count here are the in-tree rebuild's, artefact sha256 7cd7d83e9e599dded72271ed57b0224aafb4a41224041019f802ba0613aa21fc.
- **source**: official_mlp_20261212 rebuild archive (metrics.json, manifest.json, checksums.sha256, both prediction exports), regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 2

### O06

- **outcome**: accuracy, naive slice split
- **cohort**: Official OASIS-1 release, rebuilt acquisition-level MLP, 205 subjects
- **denominator**: 205 subjects
- **estimate**: 0.9951
- **interval**: [0.9854, 1.0000]
- **note**: Rebuilt on the release's own 205-subject workbook, 5 folds seed 20261212, acquisition-level MLP with probabilities averaged within subject. Per-subject predictions are not shippable under the DUA.
- **source**: official_mlp_20261212 rebuild archive (metrics.json, manifest.json, checksums.sha256, both prediction exports), regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 2

### O07

- **outcome**: balanced accuracy, naive slice split
- **cohort**: Official OASIS-1 release, rebuilt acquisition-level MLP, 205 subjects
- **denominator**: 205 subjects
- **estimate**: 0.9929
- **interval**: [0.9766, 1.0000]
- **note**: Rebuilt on the release's own 205-subject workbook, 5 folds seed 20261212, acquisition-level MLP with probabilities averaged within subject. Per-subject predictions are not shippable under the DUA.
- **source**: official_mlp_20261212 rebuild archive (metrics.json, manifest.json, checksums.sha256, both prediction exports), regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 2

### O08

- **outcome**: accuracy, patient-grouped split
- **cohort**: Official OASIS-1 release, rebuilt acquisition-level MLP, 205 subjects
- **denominator**: 205 subjects
- **estimate**: 0.6488
- **interval**: [0.5805, 0.7122]
- **note**: Rebuilt on the release's own 205-subject workbook, 5 folds seed 20261212, acquisition-level MLP with probabilities averaged within subject. Per-subject predictions are not shippable under the DUA.
- **source**: official_mlp_20261212 rebuild archive (metrics.json, manifest.json, checksums.sha256, both prediction exports), regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 2

### O09

- **outcome**: balanced accuracy, patient-grouped split
- **cohort**: Official OASIS-1 release, rebuilt acquisition-level MLP, 205 subjects
- **denominator**: 205 subjects
- **estimate**: 0.5820
- **interval**: [0.5166, 0.6485]
- **note**: Rebuilt on the release's own 205-subject workbook, 5 folds seed 20261212, acquisition-level MLP with probabilities averaged within subject. Per-subject predictions are not shippable under the DUA.
- **source**: official_mlp_20261212 rebuild archive (metrics.json, manifest.json, checksums.sha256, both prediction exports), regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 2

### O10

- **outcome**: per-class recall, both splits
- **cohort**: Official OASIS-1 release, rebuilt acquisition-level MLP, 205 subjects
- **denominator**: 205 subjects
- **estimate**: naive 1.0000 control and 0.9857 impaired; grouped 0.7926 control and 0.3714 impaired
- **note**: Rebuilt on the release's own 205-subject workbook, 5 folds seed 20261212, acquisition-level MLP with probabilities averaged within subject. Per-subject predictions are not shippable under the DUA.
- **source**: official_mlp_20261212 rebuild archive (metrics.json, manifest.json, checksums.sha256, both prediction exports), regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 2

### O11

- **outcome**: cost of the naive split, in points
- **cohort**: Official OASIS-1 release, rebuilt acquisition-level MLP, 205 subjects
- **denominator**: 205 subjects
- **estimate**: 34.6 accuracy points and 41.1 balanced-accuracy points
- **note**: Subtracting the grouped cells from the naive ones.
- **source**: official_mlp_20261212 rebuild archive (metrics.json, manifest.json, checksums.sha256, both prediction exports), regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 2

### O12

- **outcome**: McNemar between splits, paired at subject level
- **cohort**: Official OASIS-1 release, rebuilt acquisition-level MLP, 205 subjects
- **denominator**: 205 subjects
- **estimate**: 71 against 0
- **interval**: exact p = 8.5e-22
- **note**: The grouped split gets nothing right that the naive split gets wrong. The published arm reported no McNemar at all.
- **source**: official_mlp_20261212 rebuild archive (metrics.json, manifest.json, checksums.sha256, both prediction exports), regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 2

### O13

- **outcome**: where the published cells fall relative to the rebuilt intervals
- **cohort**: rebuilt cells against the published cells
- **estimate**: published grouped 0.607 and 0.549 inside the rebuilt grouped intervals; published naive 0.937 and 0.924 below the rebuilt naive intervals, so the naive half of the gap is larger in the rebuild rather than merely noisier
- **note**: A re-implementation that lands above the published cells, not a reproduction of them. The published figures 0.937, 0.924, 0.607 and 0.549 are recorded in the notes of O01 to O05 rather than carried as live estimates.
- **source**: arithmetic over O01 to O09, derived
- **checkable here**: yes
- **provenance**: path:claims/claim_table.csv
- **paper**: section 2

### E01

- **outcome**: seed-averaged movement, exposed against unexposed arm
- **cohort**: 347 subjects, matched exposure
- **denominator**: 30 fits, three seeds, five folds
- **estimate**: accuracy +0.0041; balanced accuracy +0.0560
- **interval**: [-0.017, +0.026] and [+0.030, +0.088]
- **note**: Reproduced by the delivered code on the same zip, 30 fits: +0.0041 [-0.0173, +0.0259] accuracy and +0.0560 [+0.0298, +0.0876] balanced accuracy.
- **source**: exposure_control_rebuild_2026-12-12, results/run2_comparison.md and results/run2_cells.json (delivered experiments/09 code, unmodified), regenerated
- **checkable here**: no
- **provenance**: archive:exposure_control_rebuild
- **paper**: section 2

### E02

- **outcome**: balanced-accuracy and accuracy difference at fold-seed level
- **cohort**: ten same-basin fold-seed pairs
- **denominator**: 10 pairs
- **estimate**: balanced accuracy +0.0747 with sd 0.1344; accuracy +0.0115
- **interval**: t95 [-0.0214, +0.1709] and [-0.0211, +0.0440], sign test p 0.172
- **note**: Reproduced: +0.0747 with sd 0.1344 and t95 [-0.0215, +0.1709], positive in 7 of 10 at sign test p 0.172; accuracy +0.0115, t95 [-0.0211, +0.0440]. The balanced lower bound lands 0.0001 below the published -0.0214; every other cell is identical at published precision.
- **source**: exposure_control_rebuild_2026-12-12, results/run2_comparison.md and results/run2_cells.json (delivered experiments/09 code, unmodified), regenerated
- **checkable here**: no
- **provenance**: archive:exposure_control_rebuild
- **paper**: section 2

### E03

- **outcome**: paired difference between the two movements
- **cohort**: ten same-basin fold-seed pairs
- **denominator**: 10 pairs
- **estimate**: +0.0633
- **interval**: t95 [-0.0321, +0.1586]
- **note**: Reproduced exactly: +0.0633, t95 [-0.0321, +0.1586].
- **source**: exposure_control_rebuild_2026-12-12, results/run2_comparison.md and results/run2_cells.json (delivered experiments/09 code, unmodified), regenerated
- **checkable here**: no
- **provenance**: archive:exposure_control_rebuild
- **paper**: section 2

### E04

- **outcome**: per-class direction agreement with the audit
- **cohort**: four CDR classes, matched exposure
- **denominator**: four classes
- **estimate**: Pearson r 0.81
- **note**: Reproduced: Pearson r 0.814, which is the published 0.81 at two decimals. 25 of 30 fits collapse to Non Demented and 10 of 15 fold-seed pairs agree, both as published.
- **source**: exposure_control_rebuild_2026-12-12, results/run2_comparison.md and results/run2_cells.json (delivered experiments/09 code, unmodified), regenerated
- **checkable here**: no
- **provenance**: archive:exposure_control_rebuild
- **paper**: section 2

### S01

- **outcome**: flip predicted by the signed similarity difference, held-out AUC
- **cohort**: Official OASIS-1 release, 205 subjects at CDR 0 or 0.5, 70 matched pairs, 65 targeted
- **denominator**: 140 subjects, two folds
- **estimate**: 0.815 and 0.792
- **interval**: per fold, no interval
- **note**: Script ships at experiments/05_magnitude/held_out_graded.py and grades both the signed difference and the magnitude; its input, measures_per_subject.csv, is withheld under the OASIS-1 agreement, so the values are the ones the script recorded when written and the run's own CSV.
- **source**: experiments/05_magnitude/held_out_graded.py, regenerated
- **checkable here**: yes
- **provenance**: path:experiments/05_magnitude/held_out_graded.py
- **paper**: section 4

### S02

- **outcome**: flip predicted by the magnitude of the similarity gap, held-out AUC
- **cohort**: Official OASIS-1 release, 205 subjects at CDR 0 or 0.5, 70 matched pairs, 65 targeted
- **denominator**: 140 subjects, two folds
- **estimate**: 0.470 and 0.453
- **interval**: per fold, no interval
- **note**: Script ships at experiments/05_magnitude/held_out_graded.py and grades both the signed difference and the magnitude; its input, measures_per_subject.csv, is withheld under the OASIS-1 agreement, so the values are the ones the script recorded when written and the run's own CSV.
- **source**: experiments/05_magnitude/held_out_graded.py, regenerated
- **checkable here**: yes
- **provenance**: path:experiments/05_magnitude/held_out_graded.py
- **paper**: section 4

### F01

- **outcome**: thresholds fixed before any number existed, at 07:10
- **cohort**: the magnitude prediction test
- **estimate**: out-of-sample R squared at least 0.05 in both directions, bootstrap lower bound above zero, out-of-sample MAE below the training-mean baseline; fails if R squared is at or below zero in either direction
- **note**: The thresholds as written in PRE_REGISTRATION_predictive.md at 07:10 IST, before any number existed.
- **source**: routeA-predictive-20261212 run archive (predictive.json, folds.csv, predictions_oos.csv, PRE_REGISTRATION_predictive.md, checksums.sha256), regenerated
- **checkable here**: yes
- **provenance**: archive:routeA-predictive-20261212
- **paper**: section 4

### F02

- **outcome**: split construction
- **cohort**: the magnitude prediction test
- **denominator**: 162 subjects in two halves
- **estimate**: pairs split together, so both members of a matched pair stay in one half; the 81/81 class balance holds in both halves; nothing from the held-out half enters the fit, standardisation statistics included; 40 pairs and 80 people in one half against 41 pairs and 82 in the other
- **note**: From PRE_REGISTRATION_predictive.md and out/folds.csv: 40 pairs / 80 people against 41 pairs / 82 people, each half balanced 40/40 and 41/41, the standardisation computed on the training half only.
- **source**: routeA-predictive-20261212 run archive (predictive.json, folds.csv, predictions_oos.csv, PRE_REGISTRATION_predictive.md, checksums.sha256), regenerated
- **checkable here**: yes
- **provenance**: archive:routeA-predictive-20261212
- **paper**: section 4

### F03

- **outcome**: out-of-sample R squared and MAE, both directions
- **cohort**: full-frame export, magnitude prediction test
- **denominator**: two directions
- **estimate**: minus 0.170 [-0.320, -0.064] with MAE 0.534 against a 0.503 baseline; plus 0.046 [-0.057, +0.156] with MAE 0.532 against 0.546
- **interval**: bootstrap, per direction
- **note**: Two of the twelve cells: export full frame, direction 1 and direction 2, with their bootstrap intervals and MAE against the training-mean baseline.
- **source**: routeA-predictive-20261212 run archive (predictive.json, folds.csv, predictions_oos.csv, PRE_REGISTRATION_predictive.md, checksums.sha256), regenerated
- **checkable here**: yes
- **provenance**: archive:routeA-predictive-20261212
- **paper**: section 4

### F04

- **outcome**: distribution of out-of-sample R squared across splits
- **cohort**: full-frame export, twenty alternative pair-level splits
- **denominator**: twenty splits
- **estimate**: median minus 0.079, range minus 0.459 to plus 0.046
- **note**: From r2_median_over_splits, r2_min_over_splits and r2_max_over_splits: 21 splits recorded, the primary plus 20 alternatives, and no split with both directions positive.
- **source**: routeA-predictive-20261212 run archive (predictive.json, folds.csv, predictions_oos.csv, PRE_REGISTRATION_predictive.md, checksums.sha256), regenerated
- **checkable here**: yes
- **provenance**: archive:routeA-predictive-20261212
- **paper**: section 4

### F05

- **outcome**: out-of-sample R squared, both directions and the split median
- **cohort**: native RAW full frame
- **denominator**: two directions, twenty splits
- **estimate**: minus 0.166 and plus 0.028; median minus 0.058
- **note**: Two of the twelve cells plus the split summary: native RAW full frame, both directions, and the median over the 20 alternatives.
- **source**: routeA-predictive-20261212 run archive (predictive.json, folds.csv, predictions_oos.csv, PRE_REGISTRATION_predictive.md, checksums.sha256), regenerated
- **checkable here**: yes
- **provenance**: archive:routeA-predictive-20261212
- **paper**: section 4

### F06

- **outcome**: out-of-sample R squared, both directions and the split median
- **cohort**: per-acquisition RAW full frame
- **denominator**: two directions, twenty splits
- **estimate**: minus 0.219 and plus 0.030; median minus 0.056
- **note**: Two of the twelve cells plus the split summary: per-acquisition RAW full frame, both directions, and the median over the 20 alternatives.
- **source**: routeA-predictive-20261212 run archive (predictive.json, folds.csv, predictions_oos.csv, PRE_REGISTRATION_predictive.md, checksums.sha256), regenerated
- **checkable here**: yes
- **provenance**: archive:routeA-predictive-20261212
- **paper**: section 4

### F07

- **outcome**: why the linear relation cannot be evaluated
- **cohort**: brain-interior arm, magnitude prediction test
- **denominator**: 80 training people
- **estimate**: the logistic saturates, the training-half movement becomes near-constant, the slope explodes, and held-out R squared runs from minus ten to minus a hundred thousand; the six brain-interior cells run from minus 40.96 to minus 239976.77, which the paper writes as minus 41 to minus 240,000
- **note**: The six brain-interior cells: export minus 40.96 and minus 11341.67, native minus 201499.55 and minus 423.47, per-acquisition minus 239976.77 and minus 231.85. They are large negatives because the relation is not estimable at 80 training people: the logistic saturates, the training-half movement becomes near-constant and the slope explodes. The write-up quotes the range as minus 41 to minus 240,000. No brain-interior figure may be quoted without that qualifier.
- **source**: routeA-predictive-20261212 run archive (predictive.json, folds.csv, predictions_oos.csv, PRE_REGISTRATION_predictive.md, checksums.sha256), regenerated
- **checkable here**: yes
- **provenance**: archive:routeA-predictive-20261212
- **paper**: section 4

### F08

- **outcome**: mean movement among fitted people against unseen people
- **cohort**: movement as a fit-dependent quantity
- **estimate**: 0.40 to 0.45 among the people a model was fitted on; 0.05 to 0.25 among people that model never saw
- **note**: From m_train_mean and m_test_mean on the full-frame arms: 0.451 and 0.249, 0.401 and 0.052, 0.429 and 0.192, 0.398 and 0.063, 0.435 and 0.153, 0.395 and 0.059.
- **source**: routeA-predictive-20261212 run archive (predictive.json, folds.csv, predictions_oos.csv, PRE_REGISTRATION_predictive.md, checksums.sha256), regenerated
- **checkable here**: yes
- **provenance**: archive:routeA-predictive-20261212
- **paper**: section 4

### F09

- **outcome**: whether the association reappears inside a held-out half
- **cohort**: full-frame export, inside a held-out half
- **estimate**: plus 0.19 one way and minus 0.12 the other
- **note**: From r_test on the export full frame: plus 0.189 in direction 1 and minus 0.123 in direction 2.
- **source**: routeA-predictive-20261212 run archive (predictive.json, folds.csv, predictions_oos.csv, PRE_REGISTRATION_predictive.md, checksums.sha256), regenerated
- **checkable here**: yes
- **provenance**: archive:routeA-predictive-20261212
- **paper**: section 4

### F10

- **outcome**: the leak caught in the first version of the run
- **cohort**: the magnitude prediction test
- **estimate**: the first version refitted the logistic inside the held-out half; the run caught it before reporting anything; the leak-free version is the one reported and it fails
- **note**: Stated in the write-up in the paper's own voice. The routeA package does not carry this note, so the row remains quoted and the gap is named.
- **source**: the run's own account of its first version; not documented in the routeA package, quoted
- **checkable here**: no
- **provenance**: no artefact in repo:the run's own account; a narrative with no artefact behind it, and the routeA package documents no first version [no artefact can exist: the run's own outputs were never kept]
- **paper**: section 4

### X01

- **outcome**: bootstrap convention carried by the metric columns
- **cohort**: every arm in the document
- **estimate**: 2,000 subject or person resamples, seed 20261212, wherever an interval is reported
- **note**: The construction table states it once per arm rather than repeating it in prose. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: provenance records and the two run archives, regenerated
- **checkable here**: yes
- **provenance**: path:runs/provenance/claim_table.json
- **paper**: section 6

### X02

- **outcome**: model hyperparameters as recorded in the run manifest
- **cohort**: MLP-3D, official release
- **estimate**: MLP(256) with alpha 1e-3 and max_iter 800, random_state 1000; PCA 120 components with random_state 0
- **note**: Recorded in the archive's recipe block.
- **source**: official_mlp_20261212 rebuild archive, manifest.json, regenerated
- **checkable here**: yes
- **provenance**: archive:official_mlp_20261212
- **paper**: section 6

### X03

- **outcome**: alternative split seeds
- **cohort**: Route A arms and the magnitude test
- **estimate**: seeds 0 and 100 to 119, twenty alternative pair-level splits beside the primary
- **note**: folds.csv materialises every fold assignment for every seed.
- **source**: routeA-predictive-20261212 run archive, folds.csv, regenerated
- **checkable here**: yes
- **provenance**: archive:routeA-predictive-20261212
- **paper**: section 6

### X04

- **outcome**: published accuracy under patient-aware evaluation of the Kaggle-hosted collection
- **cohort**: prior work on OASIS leakage
- **estimate**: accuracy falling from 100 to about 46 under patient-aware evaluation
- **note**: Cited as prior work the document extends, not as something it overturns.
- **source**: Santhoshkumar and Lanitha, Scientific Reports, 14 November 2026, doi 10.1038/s41598-026-77108-1, citation
- **checkable here**: yes
- **provenance**: quoted:Santhoshkumar and Lanitha, Scientific Reports, 14 November 2026, doi 10.1038/s41598-026-77108-1 | the accuracy it reports under patient-aware evaluation
- **paper**: section 3

### X05

- **outcome**: published inflation from slice-level splits
- **cohort**: prior work on OASIS leakage
- **estimate**: slice-level inflation of 28 to 45 points on OASIS
- **note**: Experimental demonstration, cited as prior work.
- **source**: Yagis et al., Scientific Reports 11:22544 (2021), doi 10.1038/s41598-021-01681-w, citation
- **checkable here**: yes
- **provenance**: quoted:Yagis et al., Scientific Reports 11:22544 (2021), doi 10.1038/s41598-021-01681-w | the slice-level inflation it reports on OASIS
- **paper**: section 3

### X06

- **outcome**: published split-quality survey
- **cohort**: prior work on OASIS leakage
- **estimate**: subject-wise splits at 66 to 90 percent against 95 to 99 in high-risk ones
- **note**: Review of 44 studies, cited as prior work.
- **source**: Young et al., Diagnostics 15(18):2348 (2025), citation
- **checkable here**: yes
- **provenance**: quoted:Young et al., Diagnostics 15(18):2348 (2025) | the split-quality survey it reports
- **paper**: section 3

### X07

- **outcome**: the narrower claim the document makes
- **cohort**: this document
- **estimate**: the asymmetry: the accuracy difference does not survive correction while the balanced-accuracy difference does
- **note**: The document does not claim that OASIS leakage is unstudied or that it is the first to show it.
- **source**: scope
- **checkable here**: no
- **provenance**: path:docs/writeup.md
- **paper**: section 3

### X08

- **outcome**: published direction of the effect of training exposure
- **cohort**: prior work on what training exposure does
- **estimate**: training exposure moves predictions with its sign
- **note**: Cited as prior work; restored after a revision dropped it for layout.
- **source**: Knolle et al., arXiv 2609.17223, citation
- **checkable here**: yes
- **provenance**: quoted:Knolle et al., arXiv 2609.17223 | the direction of the training-exposure effect it reports
- **paper**: section 3

### H01

- **outcome**: the external-site cohort
- **cohort**: ON-Harmony, OpenNeuro ds004712
- **denominator**: participants
- **estimate**: 20 participants, 165 T1w volumes, eight scanner instances at five sites and three vendors
- **source**: onh_run_20261212, results.json (dataset), manifest_sessions.csv, cohort
- **checkable here**: yes
- **provenance**: archive:onh_run_20261212
- **paper**: section 5

### W01

- **outcome**: the fixed evaluation panel and the exposure acquisition assignment
- **cohort**: the Kaggle 2D slice export, 347 patients, five patient-disjoint folds
- **denominator**: 347 patients
- **estimate**: 13 evaluation positions per patient, 4,511 evaluation slices, identical at every dose
- **note**: Frozen in spec.md before any decode. Every patient holds at least two complete acquisitions in one visit, so the evaluation acquisition is the lowest-numbered and the exposure acquisition the next one in the same session; no patient is excluded and no class is dropped.
- **source**: exposure_curve_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/exposure_curve_20261215/outputs/panel.json
- **paper**: section 2

### R01

- **outcome**: true-class score change, the gradient-selected window removed
- **cohort**: 347 patients, 86,437 slices, the 61 stored positions 100 to 160, 17 positions removed
- **denominator**: 347 patients
- **estimate**: -0.0026
- **interval**: -0.0056 to +0.0004, paired patient bootstrap 2,000 draws seed 20261215, fold-routed
- **note**: Fold-routed: the gradient-selected window is removed from that fold's held-out patients only, the five routed edits are stitched into one pooled 347-patient panel, and the interval comes from the same pooled vector. Score 0.6263 against 0.6290 with nothing removed. The interval includes zero. The whole-panel reading this replaces is retained in outputs/windows.json and labelled as the whole-panel reading: it removed each fold's window from every patient and averaged the five results.
- **source**: window_removal_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/window_removal_20261215/outputs/routed.json
- **paper**: section 7

### RF01

- **outcome**: unweighted AUROC, original (unedited) arm, patient-level frozen border protocol
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients, four CDR classes; frozen-model border refit border_refit_20261215
- **denominator**: 347 patients
- **estimate**: 0.7876, written in the report as 0.788
- **interval**: none on the point estimate in scores.json auroc.unweighted.original; contrasts carry intervals under contrasts_vs_original
- **note**: Unweighted original arm. Written in the report as 0.788. Self-paste uses the same point (RF02). Key auroc.unweighted.original. Protocol and replay: outputs/protocol.json and outputs/replay_receipt.json.
- **source**: border_refit_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/border_refit_20261215/outputs/scores.json
- **paper**: section 3

### ES01

- **outcome**: accuracy points, same-person gallery minus unrelated gallery, patient-level 5-NN sham
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients; matched exposure sham at dose 8 slots
- **denominator**: 347 patients
- **estimate**: 10.95
- **interval**: 7.78 to 14.12 accuracy points (paired patient bootstrap) from contrasts.same_minus_unrelated.accuracy_interval
- **note**: Headline +10.95 pp is contrasts.same_minus_unrelated.accuracy_points (unrounded ~10.951). Displayed arm scores 86.46% and 75.50% (from arms.same_person.accuracy and arms.unrelated.accuracy) subtract to 10.96 after rounding those two displays; the claim uses the unrounded contrast. Dose 8; 347 patients.
- **source**: exposure_curve_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/exposure_curve_20261215/outputs/sham.json
- **paper**: section 4

### INV01

- **outcome**: inventory named in the three-pager: research probes and numbered experiment directories
- **cohort**: this repository
- **denominator**: probe-folder rows of research/REGISTRY.md; numbered dirs under experiments/
- **estimate**: 31 probes and 22 experiment directories
- **interval**: n/a
- **note**: Counts the probe-folder rows of research/REGISTRY.md (excluding archive and figure artefact rows) and the 22 numbered directories under experiments/. Named in the three-pager full-experiment index sentence.
- **source**: tree inventory, count
- **checkable here**: yes
- **provenance**: path:research/REGISTRY.md
- **paper**: section 5

### H02

- **outcome**: cross-scanner rank-1 identity recovery, 1-NN
- **cohort**: the four scanners that scanned all 20 participants
- **denominator**: 20 participants
- **estimate**: 0.5292 closed-set rank-1, twelve ordered pairs, galleries of 20 images, 240 person-queries
- **interval**: chance 0.05
- **note**: The cross-scanner headline, and the only independent cross-scanner estimate in this arm. Mean rank of the true match 3.46 of 20; shuffled-label control 0.044 and derangement 0.033, both below chance. Read out of the delivered run package.
- **source**: onh_run_20261212, results.json, X4, regenerated
- **checkable here**: yes
- **provenance**: archive:onh_run_20261212
- **paper**: section 5

### W02

- **outcome**: the training gallery, held fixed across doses
- **cohort**: the same 347 patients, five folds
- **denominator**: five folds
- **estimate**: gallery 16,775 to 17,019 rows depending on the fold, constant within a fold across every dose, with constant per-class counts
- **note**: Gallery is all 61 slices of the training-only patients evaluation acquisition. At every dose d rows per evaluated patient are removed and d exposure slices added, each removal matching its replacement on class and stored position, so the row count and the class composition never move. All nine design checks pass with zero unmatched replacements.
- **source**: exposure_curve_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/exposure_curve_20261215/outputs/curve_cells.json
- **paper**: section 2

### R02

- **outcome**: true-class score change, the occlusion-selected window removed
- **cohort**: 347 patients, 86,437 slices, the 61 stored positions 100 to 160, 17 positions removed
- **denominator**: 347 patients
- **estimate**: -0.0044
- **interval**: -0.0072 to -0.0018, paired patient bootstrap 2,000 draws seed 20261215, fold-routed
- **note**: Fold-routed as R01. Score 0.6246 against 0.6290. This is the one selected window whose interval clears zero. The whole-panel reading this replaces is retained in outputs/windows.json and labelled as the whole-panel reading: it removed each fold's window from every patient and averaged the five results.
- **source**: window_removal_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/window_removal_20261215/outputs/routed.json
- **paper**: section 7

### RF02

- **outcome**: unweighted AUROC change, self-paste minus original (edit-operation control)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients; border_refit_20261215
- **denominator**: 347 patients
- **estimate**: 0.0
- **interval**: [0.0, 0.0] from contrasts_vs_original.unweighted.self_paste
- **note**: Self-paste checks whether the paste/edit operation itself changes predictions. d_auroc 0.0. Key contrasts_vs_original.unweighted.self_paste.
- **source**: border_refit_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/border_refit_20261215/outputs/scores.json
- **paper**: section 3

### ES02

- **outcome**: patient-level accuracy, same-person arm and unrelated arm (display pair)
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients; matched exposure sham at dose 8
- **denominator**: 347 patients
- **estimate**: same-person 0.8646 (86.46%); unrelated 0.7550 (75.50%); displayed difference 10.96
- **interval**: intervals not the headline; see ES01 for contrast interval
- **note**: Supports the display rounding note next to ES01: 86.46 minus 75.50 equals 10.96 displayed points, while ES01 quotes 10.95 from the unrounded contrast.
- **source**: exposure_curve_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/exposure_curve_20261215/outputs/sham.json
- **paper**: section 4

### H03

- **outcome**: cross-scanner similarity on the frozen features
- **cohort**: 20 participants, 165 volumes
- **denominator**: person pairs
- **estimate**: same-person cosine +0.328, different-person -0.232, contrast +0.560, AUC 0.925, shuffled control 0.494
- **interval**: [0.250, 0.408] on the same-person cosine, [0.495, 0.623] on the contrast, [0.892, 0.955] on AUC
- **note**: Read out of the delivered run package.
- **source**: onh_run_20261212, pair_sim.json, cross_4shared and permutation, regenerated
- **checkable here**: yes
- **provenance**: archive:onh_run_20261212
- **paper**: section 5

### W03

- **outcome**: patient-level score with a patient-disjoint gallery
- **cohort**: the fixed panel, dose zero, no same-patient exposure
- **denominator**: 347 patients
- **estimate**: 0.7522 accuracy and 0.2731 balanced accuracy at dose zero
- **note**: Unrounded in curve.csv: 0.752161 and 0.273118. Recalls 0.9586, 0.0862, 0.0476 and 0.0000. This is the zero point the curve is measured from, on this cohort and pipeline. Count read on 2026-12-18 from the artefact's own recall vector against the panel's class supports 266, 58, 21 and 2, which reproduces the stored proportion exactly.
- **source**: exposure_curve_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/exposure_curve_20261215/outputs/curve.csv
- **paper**: section 2

### R03

- **outcome**: true-class score change under random windows of the same width
- **cohort**: 347 patients, 86,437 slices, the 61 stored positions 100 to 160, 17 positions removed
- **denominator**: 347 patients
- **estimate**: -0.0019
- **interval**: -0.0072 to +0.0055 at the 2.5th and 97.5th percentile of 200 fold-routed replicates; the minimum is -0.0080
- **note**: One random contiguous 17-position window per fold per replicate, routed and scored on the same pooled panel. Both selected windows sit inside this spread, so neither is distinguishable from a random window of the same width.
- **source**: window_removal_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/window_removal_20261215/outputs/routed.json
- **paper**: section 7

### RF03

- **outcome**: unweighted AUROC, opposite-class donor border arm
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients; border_refit_20261215
- **denominator**: 347 patients
- **estimate**: 0.5819, written in the report as 0.582
- **interval**: contrast vs original d_auroc -0.2057 with interval -0.2771 to -0.1360 from contrasts_vs_original.unweighted.opposite_class_donor; written in the three-pager as a 0.206 reduction with CI -0.277 to -0.136
- **note**: Written in the report as 0.582. Paired with RF01 (0.788) as 0.788 to 0.582. Quote the estimate; do not sloganize as below chance. Key auroc.unweighted.opposite_class_donor.
- **source**: border_refit_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/border_refit_20261215/outputs/scores.json
- **paper**: section 3

### H04

- **outcome**: where the degradation happens
- **cohort**: same-vendor and different-vendor pairs
- **denominator**: person pairs
- **estimate**: same-vendor AUC 0.984 at mean same-person cosine +0.790; different-vendor AUC 0.896 at +0.097
- **note**: Similarity collapses at the vendor change while the rank order survives it. Read out of the delivered run package.
- **source**: onh_run_20261212, pair_sim.json, vendor_group, regenerated
- **checkable here**: yes
- **provenance**: archive:onh_run_20261212
- **paper**: section 5

### W04

- **outcome**: patient-level score with four same-patient slices in the gallery
- **cohort**: the fixed panel, four exposure slices per evaluated patient
- **denominator**: 347 patients
- **estimate**: 0.7752 accuracy and 0.2907 balanced accuracy at four exposure slices per patient
- **note**: Unrounded 0.775216 and 0.290748. The curve is flat between one and two slices and first separates from zero here: +2.31 accuracy points [0.86, 3.75]. Count read on 2026-12-18 from the artefact's own recall vector against the panel's class supports 266, 58, 21 and 2, which reproduces the stored proportion exactly.
- **source**: exposure_curve_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/exposure_curve_20261215/outputs/curve.csv
- **paper**: section 2

### R04

- **outcome**: balanced accuracy change under the selected windows
- **cohort**: 347 patients, 86,437 slices, the 61 stored positions 100 to 160, 17 positions removed
- **denominator**: 347 patients
- **estimate**: no detectable change
- **interval**: -0.0111 to +0.0019 for the gradient window and -0.0047 to +0.0047 for the occlusion window, paired patient bootstrap, fold-routed
- **note**: Both intervals include zero, so under routing the position effect sits on the true-class score and not on correctness. Marked structurally uncountable on 2026-12-18: no count can exist for this quantity, and it is no longer counted as debt.
- **source**: window_removal_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/window_removal_20261215/outputs/routed.json
- **paper**: section 7

### RF04

- **outcome**: unweighted AUROC, same-class donor border arm
- **cohort**: Kaggle 2D slice export: 86,437 slices, 347 patients; border_refit_20261215
- **denominator**: 347 patients
- **estimate**: 0.8807, written in the report as 0.881
- **interval**: contrast vs original d_auroc 0.0931 with interval 0.0386 to 0.1494 from contrasts_vs_original.unweighted.same_class_donor
- **note**: Same-class donor tests sensitivity to a substituted border with matched CDR class. Written as ~0.881 when rounded like RF01/RF03.
- **source**: border_refit_20261215, fresh run
- **checkable here**: yes
- **provenance**: path:research/border_refit_20261215/outputs/scores.json
- **paper**: section 3

### H05

- **outcome**: vendor against institution
- **cohort**: twelve ordered scanner pairs
- **denominator**: ordered pairs
- **estimate**: perfectly confounded across the twelve ordered pairs
- **note**: The two cannot be separated in this design. Read out of the delivered run package.
- **source**: onh_run_20261212, README_RUN.md and pair_sim.json, vendor_group, regenerated
- **checkable here**: no
- **provenance**: archive:onh_run_20261212
- **paper**: section 5

### W05

- **outcome**: patient-level score with eight same-patient slices in the gallery
- **cohort**: the fixed panel, eight exposure slices per evaluated patient
- **denominator**: 347 patients
- **estimate**: 0.8646 accuracy and 0.5476 balanced accuracy at eight exposure slices per patient
- **note**: Unrounded 0.864553 and 0.547619. Recalls 1.0000, 0.5000, 0.1905 and 0.5000 against 0.9586, 0.0862, 0.0476 and 0.0000 at dose zero, so the gain is not only the majority class. The moderate recall is one of two people. Count read on 2026-12-18 from the artefact's own recall vector against the panel's class supports 266, 58, 21 and 2, which reproduces the stored proportion exactly.
- **source**: exposure_curve_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/exposure_curve_20261215/outputs/curve.csv
- **paper**: section 2

### R05

- **outcome**: true-class score change under the five-position windows carried over from the sampled axis
- **cohort**: 347 patients, the 61 stored positions, five positions removed
- **denominator**: 347 patients
- **estimate**: +0.0027, +0.0034 and -0.0006
- **interval**: single values, no interval: the middle five, the lowest five and the highest five
- **note**: These windows are applied to every fold by construction, so routing does not change them: MIDDLE5 0.6317, LOW5 0.6324 and HIGH5 0.6284 against 0.6290. Five of 61 positions is a small edit.
- **source**: window_removal_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/window_removal_20261215/outputs/routed.json
- **paper**: section 7

### H06

- **outcome**: same-scanner against cross-scanner advantage
- **cohort**: nine people with genuine repeats, five acquisitions each
- **denominator**: nine people
- **estimate**: rank-1 0.6889 same-scanner to 0.500 cross-scanner, drop 0.189; cosine contrast drop 0.219; AUC drop 0.067; 270 person-queries at a mean chance of 0.0667, and a chance of 0.10 where the gallery is 10 images
- **interval**: [0.011, 0.352] on the rank-1 drop, [-0.023, 0.458] on the cosine contrast drop, [-0.079, 0.249] on the AUC drop
- **note**: The 0.500 exists only as the cross-scanner side of this pairing and is not a second cross-scanner estimate: it averages thirty ordered pairs per person, galleries of 20 images where the scanner is one of the four shared ones and 10 where it is phase-specific, 270 person-queries at a mean chance of 0.0667. Restricting the twelve-pair measurement to these same nine people gives 0.6296, so the difference between the two figures is the wider scanner set and the smaller galleries, not the panel. Three of the nine repeat on scanners only ten people visited, so their reference has a 10-image gallery and a chance of 0.10, and two of the five gallery scanners in their cross condition are also 10-image; the drop is paired per person so this does not bias it, but the reference is not measured against one gallery size across the nine. Positive on every measure, and two of the four intervals exclude zero: the rank-1 drop and the similarity margin in N76, which are the same contrast on two scales rather than two tests. Read out of the delivered run package.
- **source**: onh_run_20261212, results.json (same_scanner, paired_cross, drop) and pair_sim.json, repeat_matched, regenerated
- **checkable here**: yes
- **provenance**: archive:onh_run_20261212
- **paper**: section 5

### W06

- **outcome**: the change in patient-level score from same-patient exposure
- **cohort**: the fixed panel, dose eight against dose zero on the same patients
- **denominator**: 347 patients
- **estimate**: 11.2 accuracy points [7.8, 14.4] and 27.5 balanced-accuracy points [11.4, 43.1] at eight exposure slices per patient
- **interval**: paired patient bootstrap, 1,000 draws, seed 20260615
- **note**: Unrounded 11.2392 [7.781, 14.4092] and 27.4501 [11.3896, 43.0626], from curve.csv. Each draw resamples patients and recomputes per-class recall and balanced accuracy inside the draw, so the interval is paired and patient-level. Conditional on the five folds and the gallery construction. Every fit exposes the whole evaluated panel, so this is the effect of exposing the panel, not of one patient scans alone. Count read on 2026-12-18 from the artefact's own recall vector against the panel's class supports 266, 58, 21 and 2, which reproduces the stored proportion exactly.
- **source**: exposure_curve_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/exposure_curve_20261215/outputs/curve.csv
- **paper**: section 2

### R06

- **outcome**: the removal design: axis, budget and where selection reads
- **cohort**: 347 patients, 86,437 slices, the 61 stored positions 100 to 160, 17 positions removed
- **denominator**: 5 folds, 61 positions, 4,000 training-side slices per fold
- **estimate**: width 17
- **interval**: 4,000 slices per fold at seed 20261215, selection before the held-out scores are opened
- **note**: Design row. The width matches the span of the earlier 120 to 136 window so every compared window removes the same number of positions; scoring is fold-routed, and the corrected analysis is exploratory because the cohort informed the hypothesis.
- **source**: window_removal_20261215, regenerated
- **checkable here**: yes
- **provenance**: path:research/window_removal_20261215/outputs/routed.json
- **paper**: section 7

### H07

- **outcome**: where the match nearly fails
- **cohort**: GE scanner arms, n=10
- **denominator**: ten people
- **estimate**: AUC 0.556 to 0.844 depending on direction
- **note**: Read out of the delivered run package.
- **source**: onh_run_20261212, results.json, XA and XB, regenerated
- **checkable here**: yes
- **provenance**: archive:onh_run_20261212
- **paper**: section 5

### R07

- **outcome**: the delivered per-subject scores regenerate from the retained features
- **cohort**: 205 subjects at CDR 0 or 0.5, 796 per-block feature arrays, 140 evaluation subjects
- **denominator**: 140 evaluation subjects, 3 conditions
- **estimate**: 0.2000
- **interval**: 0.1050 to 0.2970 on the 33 direction-matched subjects; the 65 and 32 arms and all four permutation reference distributions match the delivered copies
- **note**: A score replay, not a fresh fit: run.py --out re-runs the delivered path3.py against the retained feature arrays in the private data root and reproduces scores_per_subject.csv byte for byte, sha256 21cf5a8358a5290453c59fd66d9ceb330a83aad914aa2bcd8a098d92bb0c569a, which is the hash the delivery recorded for that withheld file. 25 seconds. recomputed.json and permutation_reference.json come back identical.
- **source**: path3_out, score replay
- **checkable here**: yes
- **provenance**: path:research/path3_out/delivered/recomputed.json
- **paper**: section 3

### H08

- **outcome**: the PCA condition on the cross-scanner number
- **cohort**: 20 participants, 165 volumes
- **denominator**: components
- **estimate**: gallery-fit PCA, nineteen components: contrast +0.560 and AUC 0.925; fit on all 165 volumes: contrast 0.000 and AUC 0.505
- **note**: The person signal in this feature space lives entirely in the low-rank subspace the gallery defines. The same recipe as OASIS and Dallas, so the comparison is like for like and the condition is stated with the number. Read out of the delivered run package.
- **source**: onh_run_20261212, pair_sim.json, cross_4shared and cross_4shared_pca_all, regenerated
- **checkable here**: yes
- **provenance**: archive:onh_run_20261212
- **paper**: section 5
