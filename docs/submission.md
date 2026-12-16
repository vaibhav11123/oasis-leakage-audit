<!--
Canonical print PDF: docs/submission/main.tex → docs/submission.pdf (Tectonic).
This Markdown mirror carries the same scientific numbers for claim coverage and
the ledger. Keep tokens aligned with main.tex when either changes.
-->

# Patient-level leakage in the OASIS-1 Kaggle MRI slice export

Vaibhav Singh · Indian Institute of Technology Delhi ·
[vaibhavsinghiitd28@gmail.com](mailto:vaibhavsinghiitd28@gmail.com) ·
[Personal website](https://vaibhav11123.github.io/)  
FAU Pattern Recognition Lab internship assignment · December 2026  
Every number resolves to `claims/claim_table.csv` at frozen commit
[`128907d`](https://github.com/vaibhav11123/oasis-leakage-audit/tree/128907d).
[Project repository](https://github.com/vaibhav11123/oasis-leakage-audit) ·
[Experiment index (pinned snapshot)](https://github.com/vaibhav11123/oasis-leakage-audit/blob/eefd5d4/docs/README.md)

**Abstract.** Slice-wise train–test splits on 2D brain MRI can place the same patient on both sides of a fold. We audited a Kaggle derivative of OASIS-1 (86,437 MRI slices from 347 patients; four Clinical Dementia Rating classes) under random-slice and patient-grouped five-fold protocols. Under random slicing, all 347 patients overlapped the training side of a fold; patient grouping removed that overlap. On a 16×16 linear baseline scored per patient, accuracy fell from 83.00% to 76.66% and balanced accuracy from 52.79% to 27.36%. Controls then changed one part of the evaluation at a time—slice position and window removal, frozen image borders, same-patient gallery exposure, and wrong training labels. The results show why patient-level splits, aggregate-then-score decisions, and balanced accuracy belong in reports on this benchmark.

*Index Terms—* data leakage, MRI, OASIS-1, patient-level evaluation, cross-validation.

## 1. Split design and scoring

Prior work has documented slice-level leakage in brain MRI classification, including on OASIS. Complete patient overlap under slice-wise splits of this Kaggle export has already been reported. This audit adds three things: a split-by-scoring-unit comparison, a majority-baseline reading of grouped accuracy, and controls that change one part of the evaluation at a time.

**Method.** We drew five folds at seed 20261212 under two assignment rules: random slices versus patient grouping. The grouped arm was class-stratified; the slice-random arm was not, so reported gaps compare those two protocols. For a multinomial logistic baseline on 16×16 grayscale patches, we scored the same out-of-fold predictions once per slice and once per patient after averaging slice probabilities within a person.

Measured patient overlap was 347/347 under random slice splitting and 0/347 under patient grouping (N89).

**Result.** Table 1 reports accuracy / balanced accuracy for both splits and both scoring units. At patient level, random minus grouped was +6.34 percentage points accuracy (95% CI 4.03–8.93) and +25.43 points balanced accuracy (95% CI 9.17–41.60; paired patient resampling).

**Table 1. Linear baseline by split policy and scoring unit (accuracy / balanced accuracy).**

| | Random slice | Patient-grouped |
| --- | ---: | ---: |
| Per slice · 86,437 | 83.29% / 54.17% | 75.46% / 29.97% |
| Per patient · 347 | 83.00% / 52.79% | 76.66% / 27.36% |

The grouped linear model correctly classified 266 of 347 patients—exactly the always–Non Demented line. Relative to that baseline it gained seven correct Very Mild predictions and lost seven correct Non Demented predictions, so balanced accuracy rose only from 25.00% to 27.36%. Convolutional neural network (CNN) refits also favoured the slice-random protocol (patient-level accuracy gaps 19.59–22.77 points across recorded runs).

*Takeaway.* Accuracy alone can hide majority-class collapse; report patient-level splits, aggregate-then-score decisions, and balanced accuracy beside accuracy.

## 2. Slice position and attribution

**Question.** Does performance vary with stored slice position, and do attribution-selected windows carry more model score than equal-width random windows?

**Method.** We plotted linear-model slice accuracy across the 61 stored positions (indices 100–160). Separately, on a reconstructed CNN, gradient-times-input and occlusion each selected a contiguous 17-position window from training-side data per fold; that window was removed from the fold's held-out patient predictions and compared with 200 matched-width random-window evaluations.

**Result.** Grouped slice-level accuracy ranged from 71.4% to 77.3% across positions. Gradient removal changed mean true-class score by −0.0026 (95% CI −0.0056 to +0.0004); occlusion by −0.0044 (95% CI −0.0072 to −0.0018). Both lay within the random-window percentile span −0.0072 to +0.0055. Stored indices are not a shared anatomical plane.

*Takeaway.* Selected windows are not distinguishable from random same-width deletions on this panel, so we do not claim a privileged anatomical band.

## 3. Frozen-model border intervention

We next asked whether a thin border edit can move held-out scores when the model and image interior stay fixed.

**Question.** Can changing the outer ring alter patient-level scores while the fitted model and the image interior remain unchanged?

**Method and result.** On the same 347 patients, a frozen logistic model per fold compared four arms at the same stored position: original, self-paste of the patient's own border, a same-class donor border, and an opposite-class donor border. Self-paste left area under the receiver operating characteristic curve (AUROC) unchanged at 0.788. The opposite-class donor reduced AUROC by 0.206 relative to original (95% CI −0.277 to −0.136). Same-class donor AUROC was 0.881.

*Takeaway.* The substituted ring can move scores in this model; which ring features drive the effect remains open (shell/mask used separate protocols).

## 4. Same-patient exposure and wrong-label transfer

Separately, we tested two ways the evaluation can still see the same person.

**Matched gallery exposure.** With a fixed five-nearest-neighbour (5-NN) rule on 347 patients and eight replacement slots, same-patient gallery slices raised accuracy by 10.95 pp versus class- and position-matched unrelated slices (95% CI 7.78–14.12).

**Table 2. Accuracy at the same eight replacement slots.**

| Gallery replacement source | Patient accuracy |
| --- | ---: |
| Same patient | 86.46% |
| Matched unrelated patients | 75.50% |

Paired difference from unrounded estimates (ES01–ES02).

**Wrong-label transfer.** Holding the evaluation acquisition fixed and changing training labels, 1-NN adopted the imposed label for 65 of 65 targeted subjects. In 33 upward flips with a direction-matched comparator, control-adjusted movement was +0.200 (95% CI +0.105 to +0.297).

*Takeaway.* Same-person exposure and own-label corruption both move decisions when the evaluation still shares the person's records.

**Full experiment and probe index.** This PDF reports the headline split, window, border, exposure, and wrong-label controls. The repository holds 22 numbered experiment directories and 31 research probes (CNN reconstruction sweep, wrong-label/crossover, intensity/mask, anatomy, scanner checks), each with a run or documented limitation ([full experiment index](https://github.com/vaibhav11123/oasis-leakage-audit/blob/128907d/docs/README.md)).

## 5. Limits, reproducibility, and AI use

*Overall.* Random slice splits leak patients into both sides of a fold; grouping removes that overlap and the optimistic score falls—especially balanced accuracy—so reports on this benchmark should split by patient, aggregate then score, and quote balanced accuracy beside accuracy.

*Limits.* The split comparison also differs in stratification; slice-position analysis is exploratory; border sensitivity is for the tested model. Scores describe the benchmark and its evaluation protocols, not clinical performance.

*Data and code availability.* Verified aggregates, configs, and replay instructions are in the repository at frozen commit `128907d` ([check the four cells](https://github.com/vaibhav11123/oasis-leakage-audit/tree/128907d/research/linear_converged_20261215/aggregate) · [REPRODUCE.md](https://github.com/vaibhav11123/oasis-leakage-audit/blob/128907d/REPRODUCE.md)).

*AI use.* AI assisted with coding, analysis, and documentation. Two output keys were once bound to the wrong experimental arms; correcting the mapping removed the apparent disagreements. The AI-use note records six cases where the tool was wrong ([`docs/ai-use.md`](https://github.com/vaibhav11123/oasis-leakage-audit/blob/128907d/docs/ai-use.md)).

## Acknowledgment

Data were provided in part by OASIS. Principal Investigators: D. Marcus, R. Buckner, J. Csernansky, J. Morris. Grant numbers: P50 AG05681, P01 AG03991, P01 AG026276, R01 AG021910, P20 MH071616, U24 RR021382.

## References

1. Marcus et al. OASIS cross-sectional MRI. *J Cogn Neurosci*, 2007. DOI 10.1162/jocn.2007.19.9.1498.
2. Aithal. *OASIS Alzheimer's Detection*. Kaggle dataset.
3. Yagis et al. Data leakage in brain MRI classification with 2D CNNs. *Sci Rep*, 2021. DOI 10.1038/s41598-021-01681-w.
4. Santhoshkumar and Lanitha. Patient-level and duplicate-image leakage in OASIS and KAAD. *Sci Rep*, 2026. DOI 10.1038/s41598-026-77108-1.

Every number resolves to a row in `claims/claim_table.csv`. Frozen commit `128907d`.
